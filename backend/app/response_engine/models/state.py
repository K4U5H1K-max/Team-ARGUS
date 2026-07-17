"""
Execution State Machine Enums (Phase 6).
"""

from enum import Enum


class ExecutionState(str, Enum):
    """The strict state machine for all Response Plans and Actions."""
    PLANNED = "PLANNED"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    READY = "READY"
    RUNNING = "RUNNING"
    PARTIAL_SUCCESS = "PARTIAL_SUCCESS"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    COMPLETED = "COMPLETED"
    ESCALATED = "ESCALATED"
    CANCELLED = "CANCELLED"


class ApprovalMode(str, Enum):
    """Human-in-the-loop requirements."""
    AUTO = "AUTO"      # Executes without human intervention
    MANUAL = "MANUAL"  # Waits for human approval before execution
    HYBRID = "HYBRID"  # Auto-executes, but allows human override/cancellation
