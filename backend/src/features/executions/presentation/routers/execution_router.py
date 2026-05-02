"""Execution API router."""
import asyncio
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from ...infrastructure.queue import get_execution_queue

from .....presentation.dependencies.container import (
    get_create_execution_use_case,
    get_list_executions_use_case,
    get_get_execution_use_case,
    get_cancel_execution_use_case,
    get_execution_repository,
    get_workflow_repository,
)
from .....presentation.middleware.auth_middleware import get_current_user
from ....workflows.domain.repositories.workflow_repository import WorkflowRepository
from ...application.dtos.execution_dto import (
    CreateExecutionDTO,
    ExecutionResponseDTO,
    ExecutionListItemDTO,
)
from ...application.use_cases.create_execution import CreateExecutionUseCase
from ...application.use_cases.list_executions import ListExecutionsUseCase
from ...application.use_cases.get_execution import GetExecutionUseCase
from ...application.use_cases.cancel_execution import CancelExecutionUseCase

router = APIRouter(prefix="/executions", tags=["executions"])


@router.post("", response_model=ExecutionResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_execution(
    dto: CreateExecutionDTO,
    current_user=Depends(get_current_user),
    use_case: CreateExecutionUseCase = Depends(get_create_execution_use_case),
) -> ExecutionResponseDTO:
    """Create a new execution run for a workflow."""
    return await use_case.execute(
        dto=dto,
        tenant_id=current_user.tenant_id,
        created_by=current_user.id,
    )


@router.get("", response_model=list[ExecutionListItemDTO])
async def list_executions(
    workflow_id: Optional[UUID] = None,
    current_user=Depends(get_current_user),
    use_case: ListExecutionsUseCase = Depends(get_list_executions_use_case),
) -> list[ExecutionListItemDTO]:
    """List execution runs for the tenant."""
    return await use_case.execute(
        tenant_id=current_user.tenant_id,
        workflow_id=workflow_id,
    )


@router.get("/{execution_id}", response_model=ExecutionResponseDTO)
async def get_execution(
    execution_id: UUID,
    current_user=Depends(get_current_user),
    use_case: GetExecutionUseCase = Depends(get_get_execution_use_case),
) -> ExecutionResponseDTO:
    """Get a single execution by ID."""
    execution = await use_case.execute(execution_id)
    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found",
        )
    return execution


@router.post("/{execution_id}/cancel")
async def cancel_execution(
    execution_id: UUID,
    current_user=Depends(get_current_user),
    use_case: CancelExecutionUseCase = Depends(get_cancel_execution_use_case),
) -> dict:
    """Cancel a running execution."""
    success = await use_case.execute(execution_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Execution not found or already finished",
        )
    return {"message": "Execution cancelled"}


@router.post("/{execution_id}/run")
async def run_execution(
    execution_id: UUID,
    current_user=Depends(get_current_user),
    execution_repo=Depends(get_execution_repository),
    workflow_repo: WorkflowRepository = Depends(get_workflow_repository),
) -> dict:
    """Trigger execution of a workflow run."""
    from ...domain.entities.execution import ExecutionRun, ExecutionStep

    execution = await execution_repo.get_by_id(execution_id)
    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found",
        )

    workflow = await workflow_repo.get_by_id(execution.workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Create steps from workflow nodes
    nodes = workflow.nodes
    edges = workflow.edges

    for i, node in enumerate(nodes):
        step = ExecutionStep.create(
            execution_id=execution.id,
            node_id=node.get("id", f"node_{i}"),
            node_type=node.get("type", "unknown"),
            order_index=i,
            input_data=node.get("data", {}),
        )
        execution.add_step(step)

    await execution_repo.update(execution)

    # Submit to execution queue with concurrency control and retry
    from .....presentation.dependencies.container import get_ai_agent_service
    ai_service = get_ai_agent_service()
    queue = get_execution_queue(execution_repo, ai_service=ai_service)
    if not queue._started:
        await queue.start(num_workers=2)

    await queue.submit(execution, {"nodes": nodes, "edges": edges})

    return {"message": "Execution queued", "execution_id": str(execution.id)}
