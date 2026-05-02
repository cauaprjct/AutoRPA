"""WhatsApp command service for processing user commands."""
import re
from typing import Optional
from uuid import UUID

from .....infrastructure.logging import get_logger
from ....workflows.domain.repositories.workflow_repository import WorkflowRepository
from ....executions.domain.repositories.execution_repository import ExecutionRepository
from ....executions.infrastructure.queue import execution_queue

logger = get_logger(__name__)


class WhatsAppCommand:
    """Base class for WhatsApp commands."""

    def __init__(self, user_id: UUID, tenant_id: UUID, args: list[str]):
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.args = args


class WhatsAppCommandService:
    """Service for parsing and executing WhatsApp commands."""

    def __init__(
        self,
        workflow_repo: WorkflowRepository,
        execution_repo: ExecutionRepository,
    ):
        self._workflow_repo = workflow_repo
        self._execution_repo = execution_repo

    def parse_command(self, message: str) -> tuple[str, list[str]]:
        """
        Parse WhatsApp message into command and arguments.

        Args:
            message: Raw message text

        Returns:
            Tuple of (command, arguments)
        """
        message = message.strip()

        # Check if message starts with /
        if not message.startswith("/"):
            return ("help", [])

        # Split command and args
        parts = message[1:].split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1].split() if len(parts) > 1 else []

        return (command, args)

    async def execute_command(
        self,
        command: str,
        args: list[str],
        user_id: UUID,
        tenant_id: UUID,
    ) -> str:
        """
        Execute a WhatsApp command.

        Args:
            command: Command name
            args: Command arguments
            user_id: User ID
            tenant_id: Tenant ID

        Returns:
            Response message
        """
        logger.info(
            f"Executing WhatsApp command: {command}",
            extra={
                "command": command,
                "args": args,
                "user_id": str(user_id),
                "tenant_id": str(tenant_id),
            }
        )

        try:
            if command == "run":
                return await self._handle_run(args, user_id, tenant_id)
            elif command == "status":
                return await self._handle_status(args, user_id, tenant_id)
            elif command == "list":
                return await self._handle_list(user_id, tenant_id)
            elif command == "help":
                return self._handle_help()
            else:
                return f"❌ Unknown command: /{command}\n\nType /help for available commands."

        except Exception as e:
            logger.error(f"Error executing command: {e}", exc_info=e)
            return f"❌ Error: {str(e)}\n\nPlease try again or contact support."

    async def _handle_run(
        self,
        args: list[str],
        user_id: UUID,
        tenant_id: UUID,
    ) -> str:
        """Handle /run command."""
        if not args:
            return "❌ Usage: /run <workflow_name>\n\nExample: /run Login Automation"

        workflow_name = " ".join(args)

        # Find workflow by name
        workflows = await self._workflow_repo.list_by_tenant(tenant_id)
        workflow = next(
            (w for w in workflows if w.name.lower() == workflow_name.lower()),
            None
        )

        if not workflow:
            return f"❌ Workflow not found: {workflow_name}\n\nUse /list to see available workflows."

        if workflow.status != "active":
            return f"❌ Workflow '{workflow.name}' is not active (status: {workflow.status})"

        # Create execution
        from ....executions.domain.entities.execution import ExecutionRun
        execution = ExecutionRun.create(
            workflow_id=workflow.id,
            tenant_id=tenant_id,
            created_by=user_id,
        )

        # Save execution
        execution = await self._execution_repo.create(execution)

        # Queue execution
        await execution_queue.enqueue(execution.id)

        return (
            f"✅ Workflow started!\n\n"
            f"📋 Name: {workflow.name}\n"
            f"🆔 Execution ID: {str(execution.id)[:8]}...\n"
            f"📊 Status: {execution.status}\n\n"
            f"Use /status {str(execution.id)[:8]} to check progress."
        )

    async def _handle_status(
        self,
        args: list[str],
        user_id: UUID,
        tenant_id: UUID,
    ) -> str:
        """Handle /status command."""
        if not args:
            # Show recent executions
            executions = await self._execution_repo.list_by_tenant(tenant_id)
            recent = executions[:5]

            if not recent:
                return "📋 No executions found.\n\nUse /run <workflow> to start one."

            lines = ["📊 Recent Executions:\n"]
            for exec in recent:
                status_emoji = {
                    "completed": "✅",
                    "failed": "❌",
                    "running": "🔄",
                    "pending": "⏳",
                    "cancelled": "🚫",
                }.get(exec.status, "❓")

                lines.append(
                    f"{status_emoji} {str(exec.id)[:8]}... - {exec.status}"
                )

            lines.append("\nUse /status <id> for details.")
            return "\n".join(lines)

        # Show specific execution
        exec_id_prefix = args[0]

        # Find execution by ID prefix
        executions = await self._execution_repo.list_by_tenant(tenant_id)
        execution = next(
            (e for e in executions if str(e.id).startswith(exec_id_prefix)),
            None
        )

        if not execution:
            return f"❌ Execution not found: {exec_id_prefix}\n\nUse /status to see recent executions."

        # Get workflow name
        workflow = await self._workflow_repo.get_by_id(execution.workflow_id)
        workflow_name = workflow.name if workflow else "Unknown"

        status_emoji = {
            "completed": "✅",
            "failed": "❌",
            "running": "🔄",
            "pending": "⏳",
            "cancelled": "🚫",
        }.get(execution.status, "❓")

        lines = [
            f"{status_emoji} Execution Status\n",
            f"🆔 ID: {str(execution.id)[:8]}...",
            f"📋 Workflow: {workflow_name}",
            f"📊 Status: {execution.status}",
            f"📅 Created: {execution.created_at.strftime('%Y-%m-%d %H:%M')}",
        ]

        if execution.started_at:
            lines.append(f"▶️  Started: {execution.started_at.strftime('%H:%M:%S')}")

        if execution.completed_at:
            lines.append(f"🏁 Completed: {execution.completed_at.strftime('%H:%M:%S')}")
            duration = (execution.completed_at - execution.started_at).total_seconds()
            lines.append(f"⏱️  Duration: {duration:.1f}s")

        if execution.steps:
            completed_steps = sum(1 for s in execution.steps if s.status == "completed")
            lines.append(f"📈 Progress: {completed_steps}/{len(execution.steps)} steps")

        if execution.error_message:
            lines.append(f"\n❌ Error: {execution.error_message}")

        return "\n".join(lines)

    async def _handle_list(
        self,
        user_id: UUID,
        tenant_id: UUID,
    ) -> str:
        """Handle /list command."""
        workflows = await self._workflow_repo.list_by_tenant(tenant_id)

        if not workflows:
            return "📋 No workflows found.\n\nCreate one in the web app first."

        # Filter active workflows
        active = [w for w in workflows if w.status == "active"]

        if not active:
            return "📋 No active workflows.\n\nActivate a workflow in the web app."

        lines = ["📋 Active Workflows:\n"]
        for wf in active[:10]:  # Limit to 10
            node_count = len(wf.nodes)
            lines.append(f"• {wf.name} ({node_count} steps)")

        lines.append(f"\nTotal: {len(active)} workflows")
        lines.append("\nUse /run <name> to execute.")

        return "\n".join(lines)

    def _handle_help(self) -> str:
        """Handle /help command."""
        return (
            "🤖 AutoRPA WhatsApp Bot\n\n"
            "Available Commands:\n\n"
            "📋 /list\n"
            "   List your active workflows\n\n"
            "▶️  /run <workflow_name>\n"
            "   Start a workflow execution\n"
            "   Example: /run Login Automation\n\n"
            "📊 /status [execution_id]\n"
            "   Check execution status\n"
            "   Without ID: shows recent executions\n"
            "   With ID: shows detailed status\n\n"
            "❓ /help\n"
            "   Show this help message\n\n"
            "Need help? Visit the web app or contact support."
        )
