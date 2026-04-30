"""FastAPI router for workflow endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from .....presentation.dependencies.container import (
    get_create_workflow_use_case,
    get_list_workflows_use_case,
    get_get_workflow_use_case,
    get_update_workflow_use_case,
    get_delete_workflow_use_case,
)
from .....presentation.middleware.auth_middleware import get_current_user
from ...application.use_cases.create_workflow import CreateWorkflowUseCase
from ...application.use_cases.list_workflows import ListWorkflowsUseCase
from ...application.use_cases.get_workflow import (
    GetWorkflowUseCase,
    WorkflowNotFoundError as GetWorkflowNotFoundError,
)
from ...application.use_cases.update_workflow import UpdateWorkflowUseCase, WorkflowNotFoundError
from ...application.use_cases.delete_workflow import DeleteWorkflowUseCase
from ...domain.services.workflow_validator import WorkflowValidationError
from ...application.dtos.workflow_dto import CreateWorkflowDTO, UpdateWorkflowDTO
from ..schemas.workflow_schemas import (
    CreateWorkflowRequest,
    UpdateWorkflowRequest,
    WorkflowResponse,
    WorkflowListResponse,
)


router = APIRouter(
    prefix="/workflows",
    tags=["Workflows"],
)


@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
    request: CreateWorkflowRequest,
    current_user: Annotated[dict, Depends(get_current_user)],
    use_case: Annotated[CreateWorkflowUseCase, Depends(get_create_workflow_use_case)],
) -> WorkflowResponse:
    """Create a new workflow."""
    tenant_id = current_user.tenant_id
    user_id = current_user.id

    dto = CreateWorkflowDTO(
        name=request.name,
        description=request.description,
        nodes=[node.model_dump() for node in request.nodes],
        edges=[edge.model_dump() for edge in request.edges],
    )

    try:
        result = await use_case.execute(dto, tenant_id, user_id)
    except WorkflowValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    from .....infrastructure.cache import cache
    await cache.connect()
    await cache.delete_pattern(f"workflows:*:{tenant_id}")
    return WorkflowResponse(**result.model_dump())


@router.get("", response_model=WorkflowListResponse)
async def list_workflows(
    current_user: Annotated[dict, Depends(get_current_user)],
    use_case: Annotated[ListWorkflowsUseCase, Depends(get_list_workflows_use_case)],
) -> WorkflowListResponse:
    """List all workflows for the current tenant (with Redis cache)."""
    tenant_id = current_user.tenant_id
    cache_key = f"workflows:list:{tenant_id}"

    from .....infrastructure.cache import cache
    await cache.connect()
    cached = await cache.get(cache_key)
    if cached:
        return WorkflowListResponse(**cached)

    workflows = await use_case.execute(tenant_id)
    response = WorkflowListResponse(
        items=[WorkflowResponse(**w.model_dump()) for w in workflows],
        total=len(workflows),
    )

    await cache.set(cache_key, response.model_dump(), ttl=60)
    return response


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: UUID,
    current_user: Annotated[dict, Depends(get_current_user)],
    use_case: Annotated[GetWorkflowUseCase, Depends(get_get_workflow_use_case)],
) -> WorkflowResponse:
    """Get a specific workflow by ID."""
    tenant_id = current_user.tenant_id
    try:
        workflow = await use_case.execute(workflow_id, tenant_id)
        return WorkflowResponse(**workflow.model_dump())
    except GetWorkflowNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow with id {workflow_id} not found",
        )


@router.patch("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: UUID,
    request: UpdateWorkflowRequest,
    current_user: Annotated[dict, Depends(get_current_user)],
    use_case: Annotated[UpdateWorkflowUseCase, Depends(get_update_workflow_use_case)],
) -> WorkflowResponse:
    """Update an existing workflow."""
    dto = UpdateWorkflowDTO(
        name=request.name,
        description=request.description,
        nodes=[node.model_dump() for node in request.nodes] if request.nodes else None,
        edges=[edge.model_dump() for edge in request.edges] if request.edges else None,
        status=request.status,
    )

    tenant_id = current_user.tenant_id
    try:
        result = await use_case.execute(workflow_id, dto)
    except WorkflowValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except WorkflowNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow with id {workflow_id} not found",
        )
    from .....infrastructure.cache import cache
    await cache.connect()
    await cache.delete_pattern(f"workflows:*:{tenant_id}")
    return WorkflowResponse(**result.model_dump())


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(
    workflow_id: UUID,
    current_user: Annotated[dict, Depends(get_current_user)],
    use_case: Annotated[DeleteWorkflowUseCase, Depends(get_delete_workflow_use_case)],
) -> None:
    """Delete a workflow."""
    tenant_id = current_user.tenant_id
    deleted = await use_case.execute(workflow_id)
    from .....infrastructure.cache import cache
    await cache.connect()
    await cache.delete_pattern(f"workflows:*:{tenant_id}")
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow with id {workflow_id} not found",
        )
