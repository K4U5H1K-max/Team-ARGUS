"""
Action Execution Dispatcher (Phase 6).

Responsible for actually dispatching the actions and simulating execution.
In a real system, this interacts with external APIs, IoT controllers, and Notification services.
"""

import structlog
import asyncio
from app.response_engine.models.actions import BaseAction
from app.response_engine.models.state import ExecutionState

logger = structlog.get_logger(__name__)


class ActionDispatcher:
    async def dispatch(self, action: BaseAction) -> None:
        """
        Simulates the execution of an action.
        """
        logger.info("dispatching_action", action_id=action.action_id, action_type=action.action_type)
        action.state = ExecutionState.RUNNING
        
        # Simulate network delay for execution
        await asyncio.sleep(0.1)
        
        # Simulation: Assume success
        action.state = ExecutionState.COMPLETED
        action.result = {"status": "success", "message": f"{action.action_type} completed successfully."}
        
        logger.info("action_completed", action_id=action.action_id, action_type=action.action_type)
