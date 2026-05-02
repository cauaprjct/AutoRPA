"""WhatsApp integration router."""
from fastapi import APIRouter, Depends, Request, Form, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from twilio.request_validator import RequestValidator

from .....infrastructure.database.connection import get_db_session
from .....infrastructure.logging import get_logger
from .....infrastructure.config.settings import settings
from ....auth.presentation.dependencies import get_current_user, get_tenant_id
from ....auth.domain.entities.user import User
from ....workflows.infrastructure.repositories import WorkflowRepositoryImpl
from ....executions.infrastructure.repositories import ExecutionRepositoryImpl
from ...infrastructure.repositories import (
    WhatsAppUserRepositoryImpl,
    WhatsAppVerificationCodeRepositoryImpl,
)
from ...application.services.whatsapp_command_service import WhatsAppCommandService
from ...application.services.whatsapp_notification_service import WhatsAppNotificationService
from ...domain.entities import WhatsAppUser, WhatsAppVerificationCode
from ..schemas import *

logger = get_logger(__name__)

router = APIRouter(prefix="/integrations/whatsapp", tags=["WhatsApp Integration"])


def verify_twilio_signature(request: Request, form_data: dict) -> bool:
    """Verify Twilio webhook signature."""
    if not settings.twilio_auth_token:
        return False
    
    validator = RequestValidator(settings.twilio_auth_token)
    signature = request.headers.get("X-Twilio-Signature", "")
    url = str(request.url)
    
    return validator.validate(url, form_data, signature)


@router.post("/webhook/incoming", include_in_schema=False)
async def handle_incoming_message(
    request: Request,
    From: str = Form(...),
    Body: str = Form(...),
    session: AsyncSession = Depends(get_db_session),
):
    """Handle incoming WhatsApp messages from Twilio."""
    form_data = await request.form()
    
    # Verify signature (skip in development)
    if not settings.is_development:
        if not verify_twilio_signature(request, dict(form_data)):
            logger.warning("Invalid Twilio signature")
            raise HTTPException(status_code=403, detail="Invalid signature")
    
    phone_number = From.replace("whatsapp:", "")
    message = Body.strip()
    
    logger.info(f"Incoming WhatsApp message from {phone_number}: {message}")
    
    try:
        # Get user by phone number
        whatsapp_repo = WhatsAppUserRepositoryImpl(session)
        whatsapp_user = await whatsapp_repo.get_by_phone_number(phone_number)
        
        if not whatsapp_user or not whatsapp_user.is_verified:
            return {"message": "❌ Phone number not linked. Please link your account in the web app first."}
        
        # Parse and execute command
        workflow_repo = WorkflowRepositoryImpl(session)
        execution_repo = ExecutionRepositoryImpl(session)
        command_service = WhatsAppCommandService(workflow_repo, execution_repo)
        
        command, args = command_service.parse_command(message)
        response = await command_service.execute_command(
            command, args, whatsapp_user.user_id, whatsapp_user.tenant_id
        )
        
        # Send response via Twilio (handled by Twilio's TwiML response)
        return {"message": response}
    
    except Exception as e:
        logger.error(f"Error processing WhatsApp message: {e}", exc_info=e)
        return {"message": "❌ Error processing your message. Please try again."}


@router.post("/generate-code", response_model=GenerateCodeResponse)
async def generate_verification_code(
    request: GenerateCodeRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    """Generate verification code for linking WhatsApp account."""
    # Check if already linked
    whatsapp_repo = WhatsAppUserRepositoryImpl(session)
    existing = await whatsapp_repo.get_by_user_id(current_user.id)
    
    if existing and existing.is_verified:
        raise HTTPException(
            status_code=400,
            detail="WhatsApp account already linked"
        )
    
    # Create verification code
    code_repo = WhatsAppVerificationCodeRepositoryImpl(session)
    verification = WhatsAppVerificationCode.create(
        user_id=current_user.id,
        phone_number=request.phone_number,
    )
    await code_repo.create(verification)
    
    # Send code via WhatsApp
    notification_service = WhatsAppNotificationService(
        whatsapp_repo,
        WorkflowRepositoryImpl(session),
        ExecutionRepositoryImpl(session),
    )
    
    sent = await notification_service.send_verification_code(
        request.phone_number,
        verification.code,
    )
    
    if not sent:
        raise HTTPException(
            status_code=500,
            detail="Failed to send verification code"
        )
    
    logger.info(f"Verification code generated for user {current_user.id}")
    
    return GenerateCodeResponse(
        message="Verification code sent to your WhatsApp",
        expires_in_minutes=5,
    )


@router.post("/verify-code", response_model=VerifyCodeResponse)
async def verify_code(
    request: VerifyCodeRequest,
    current_user: User = Depends(get_current_user),
    tenant_id = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """Verify code and link WhatsApp account."""
    code_repo = WhatsAppVerificationCodeRepositoryImpl(session)
    verification = await code_repo.get_by_user_id(current_user.id)
    
    if not verification or not verification.is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired verification code"
        )
    
    verification.increment_attempts()
    
    if verification.code != request.code:
        await code_repo.update(verification)
        raise HTTPException(
            status_code=400,
            detail=f"Incorrect code. {3 - verification.attempts} attempts remaining."
        )
    
    # Mark code as used
    verification.mark_as_used()
    await code_repo.update(verification)
    
    # Create or update WhatsApp user
    whatsapp_repo = WhatsAppUserRepositoryImpl(session)
    whatsapp_user = await whatsapp_repo.get_by_user_id(current_user.id)
    
    if whatsapp_user:
        whatsapp_user.verify()
        await whatsapp_repo.update(whatsapp_user)
    else:
        whatsapp_user = WhatsAppUser.create(
            user_id=current_user.id,
            tenant_id=tenant_id,
            phone_number=verification.phone_number,
        )
        whatsapp_user.verify()
        await whatsapp_repo.create(whatsapp_user)
    
    logger.info(f"WhatsApp account linked for user {current_user.id}")
    
    return VerifyCodeResponse(
        message="WhatsApp account linked successfully!",
        verified=True,
    )


@router.get("/status", response_model=WhatsAppUserResponse)
async def get_whatsapp_status(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    """Get WhatsApp integration status."""
    whatsapp_repo = WhatsAppUserRepositoryImpl(session)
    whatsapp_user = await whatsapp_repo.get_by_user_id(current_user.id)
    
    if not whatsapp_user:
        raise HTTPException(
            status_code=404,
            detail="WhatsApp account not linked"
        )
    
    return WhatsAppUserResponse(
        id=whatsapp_user.id,
        phone_number=whatsapp_user.phone_number,
        is_verified=whatsapp_user.is_verified,
        notifications_enabled=whatsapp_user.notifications_enabled,
        created_at=whatsapp_user.created_at,
    )


@router.patch("/notifications")
async def update_notifications(
    request: UpdateNotificationsRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    """Enable or disable WhatsApp notifications."""
    whatsapp_repo = WhatsAppUserRepositoryImpl(session)
    whatsapp_user = await whatsapp_repo.get_by_user_id(current_user.id)
    
    if not whatsapp_user:
        raise HTTPException(
            status_code=404,
            detail="WhatsApp account not linked"
        )
    
    if request.enabled:
        whatsapp_user.enable_notifications()
    else:
        whatsapp_user.disable_notifications()
    
    await whatsapp_repo.update(whatsapp_user)
    
    return {"message": f"Notifications {'enabled' if request.enabled else 'disabled'}"}


@router.delete("/unlink")
async def unlink_whatsapp(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    """Unlink WhatsApp account."""
    whatsapp_repo = WhatsAppUserRepositoryImpl(session)
    whatsapp_user = await whatsapp_repo.get_by_user_id(current_user.id)
    
    if not whatsapp_user:
        raise HTTPException(
            status_code=404,
            detail="WhatsApp account not linked"
        )
    
    await whatsapp_repo.delete(whatsapp_user.id)
    
    logger.info(f"WhatsApp account unlinked for user {current_user.id}")
    
    return {"message": "WhatsApp account unlinked successfully"}
