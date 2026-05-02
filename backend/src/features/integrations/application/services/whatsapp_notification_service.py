"""WhatsApp notification service."""
from typing import Optional
from uuid import UUID

from .....infrastructure.logging import get_logger
from .....infrastructure.external.twilio_client import get_twilio_client
from ....workflows.domain.repositories.workflow_repository import WorkflowRepository
from ....executions.domain.repositories.execution_repository import ExecutionRepository
from ...domain.repositories.whatsapp_user_repository import WhatsAppUserRepository

logger = get_logger(__name__)


class WhatsAppNotificationService:
    """Service for sending WhatsApp notifications."""

    def __init__(
        self,
        whatsapp_user_repo: WhatsAppUserRepository,
        workflow_repo: WorkflowRepository,
        execution_repo: ExecutionRepository,
    ):
        self._whatsapp_user_repo = whatsapp_user_repo
        self._workflow_repo = workflow_repo
        self._execution_repo = execution_repo
        self._twilio_client = get_twilio_client()

    async def notify_execution_completed(
        self,
        execution_id: UUID,
    ) -> bool:
        """
        Notify user when execution completes successfully.

        Args:
            execution_id: Execution ID

        Returns:
            True if notification sent, False otherwise
        """
        if not self._twilio_client.is_enabled:
            logger.debug("WhatsApp not enabled, skipping notification")
            return False

        try:
            # Get execution
            execution = await self._execution_repo.get_by_id(execution_id)
            if not execution:
                logger.warning(f"Execution not found: {execution_id}")
                return False

            # Get WhatsApp user
            whatsapp_user = await self._whatsapp_user_repo.get_by_user_id(
                execution.created_by
            )
            if not whatsapp_user or not whatsapp_user.notifications_enabled:
                logger.debug("User has notifications disabled")
                return False

            # Get workflow name
            workflow = await self._workflow_repo.get_by_id(execution.workflow_id)
            workflow_name = workflow.name if workflow else "Unknown"

            # Calculate duration
            duration = 0
            if execution.started_at and execution.completed_at:
                duration = (execution.completed_at - execution.started_at).total_seconds()

            # Send notification
            message = (
                f"✅ Execution Completed!\n\n"
                f"📋 Workflow: {workflow_name}\n"
                f"🆔 ID: {str(execution_id)[:8]}...\n"
                f"⏱️  Duration: {duration:.1f}s\n"
                f"📈 Steps: {len(execution.steps)}\n\n"
                f"View details in the web app."
            )

            message_sid = await self._twilio_client.send_message(
                to=whatsapp_user.phone_number,
                body=message,
            )

            if message_sid:
                logger.info(
                    f"Execution completed notification sent",
                    extra={
                        "execution_id": str(execution_id),
                        "message_sid": message_sid,
                    }
                )
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to send completion notification: {e}", exc_info=e)
            return False

    async def notify_execution_failed(
        self,
        execution_id: UUID,
    ) -> bool:
        """
        Notify user when execution fails.

        Args:
            execution_id: Execution ID

        Returns:
            True if notification sent, False otherwise
        """
        if not self._twilio_client.is_enabled:
            return False

        try:
            # Get execution
            execution = await self._execution_repo.get_by_id(execution_id)
            if not execution:
                return False

            # Get WhatsApp user
            whatsapp_user = await self._whatsapp_user_repo.get_by_user_id(
                execution.created_by
            )
            if not whatsapp_user or not whatsapp_user.notifications_enabled:
                return False

            # Get workflow name
            workflow = await self._workflow_repo.get_by_id(execution.workflow_id)
            workflow_name = workflow.name if workflow else "Unknown"

            # Send notification
            error_msg = execution.error_message or "Unknown error"
            if len(error_msg) > 100:
                error_msg = error_msg[:97] + "..."

            message = (
                f"❌ Execution Failed\n\n"
                f"📋 Workflow: {workflow_name}\n"
                f"🆔 ID: {str(execution_id)[:8]}...\n"
                f"⚠️  Error: {error_msg}\n\n"
                f"Check the web app for details."
            )

            message_sid = await self._twilio_client.send_message(
                to=whatsapp_user.phone_number,
                body=message,
            )

            if message_sid:
                logger.info(
                    f"Execution failed notification sent",
                    extra={
                        "execution_id": str(execution_id),
                        "message_sid": message_sid,
                    }
                )
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to send failure notification: {e}", exc_info=e)
            return False

    async def send_verification_code(
        self,
        phone_number: str,
        code: str,
    ) -> bool:
        """
        Send verification code to phone number.

        Args:
            phone_number: Phone number
            code: 6-digit verification code

        Returns:
            True if sent successfully
        """
        if not self._twilio_client.is_enabled:
            logger.warning("WhatsApp not enabled, cannot send verification code")
            return False

        try:
            message = (
                f"🔐 AutoRPA Verification Code\n\n"
                f"Your code: {code}\n\n"
                f"This code expires in 5 minutes.\n"
                f"Don't share this code with anyone."
            )

            message_sid = await self._twilio_client.send_message(
                to=phone_number,
                body=message,
            )

            if message_sid:
                logger.info(
                    f"Verification code sent",
                    extra={
                        "phone_number": phone_number,
                        "message_sid": message_sid,
                    }
                )
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to send verification code: {e}", exc_info=e)
            return False
