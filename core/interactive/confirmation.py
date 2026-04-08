"""AETHER Confirmation Bridge — risk-level gating for dangerous actions.

Actions are classified by risk level. LOW actions auto-approve,
MEDIUM/HIGH require explicit confirmation through the CLI prompt system,
and CRITICAL actions require typing "confirm" to proceed.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional
import structlog

logger = structlog.get_logger()


class RiskLevel(Enum):
    LOW = "low"           # sim launch, file read, status checks
    MEDIUM = "medium"     # code execution, config changes
    HIGH = "high"         # firmware flash, file write, process kill
    CRITICAL = "critical" # file delete, system reset, deploy to hardware


@dataclass
class ConfirmationRequest:
    """A pending confirmation request."""
    action: str
    risk: RiskLevel
    details: str
    approved: Optional[bool] = None
    request_id: str = ""


# Default risk classifications for known action types
ACTION_RISK_MAP = {
    # LOW — auto-approved
    "sim_launch": RiskLevel.LOW,
    "sim_list": RiskLevel.LOW,
    "status_check": RiskLevel.LOW,
    "file_read": RiskLevel.LOW,
    "memory_search": RiskLevel.LOW,
    "learn_view": RiskLevel.LOW,
    # MEDIUM — y/n confirmation
    "code_exec": RiskLevel.MEDIUM,
    "config_change": RiskLevel.MEDIUM,
    "ros_launch": RiskLevel.MEDIUM,
    "web_browse": RiskLevel.MEDIUM,
    # HIGH — y/n with warning
    "flash_firmware": RiskLevel.HIGH,
    "file_write": RiskLevel.HIGH,
    "process_kill": RiskLevel.HIGH,
    "hw_connect": RiskLevel.HIGH,
    "deploy": RiskLevel.HIGH,
    # CRITICAL — type "confirm"
    "file_delete": RiskLevel.CRITICAL,
    "system_reset": RiskLevel.CRITICAL,
    "factory_reset": RiskLevel.CRITICAL,
    "rm_rf": RiskLevel.CRITICAL,
}


class ConfirmationBridge:
    """Manages confirmation requests for dangerous actions.

    In standalone mode, LOW actions auto-approve and others
    are logged as pending. When connected via gRPC, confirmations
    are pushed to the CLI prompt overlay system.
    """

    def __init__(self):
        self.pending: dict[str, ConfirmationRequest] = {}
        self._auto_approve_low = True

    def classify_risk(self, action: str) -> RiskLevel:
        """Get the risk level for an action type."""
        return ACTION_RISK_MAP.get(action, RiskLevel.MEDIUM)

    def request_confirmation(
        self,
        action: str,
        risk: Optional[RiskLevel] = None,
        details: str = "",
    ) -> ConfirmationRequest:
        """Create a confirmation request.

        Returns immediately for LOW risk (auto-approved).
        For other risk levels, creates a pending request.
        """
        if risk is None:
            risk = self.classify_risk(action)

        import uuid
        request = ConfirmationRequest(
            action=action,
            risk=risk,
            details=details,
            request_id=str(uuid.uuid4())[:8],
        )

        if risk == RiskLevel.LOW and self._auto_approve_low:
            request.approved = True
            logger.debug("confirmation_auto_approved", action=action)
            return request

        self.pending[request.request_id] = request
        logger.info("confirmation_requested", action=action, risk=risk.value, id=request.request_id)
        return request

    def approve(self, request_id: str) -> bool:
        """Approve a pending confirmation."""
        if request_id in self.pending:
            self.pending[request_id].approved = True
            logger.info("confirmation_approved", id=request_id)
            return True
        return False

    def deny(self, request_id: str) -> bool:
        """Deny a pending confirmation."""
        if request_id in self.pending:
            self.pending[request_id].approved = False
            logger.info("confirmation_denied", id=request_id)
            return True
        return False

    def auto_approve(self, action: str) -> bool:
        """Check if an action can be auto-approved (LOW risk only)."""
        risk = self.classify_risk(action)
        return risk == RiskLevel.LOW and self._auto_approve_low

    def get_pending(self) -> list[ConfirmationRequest]:
        """Get all pending (unapproved) confirmation requests."""
        return [r for r in self.pending.values() if r.approved is None]

    def clear_pending(self):
        """Clear all pending confirmations."""
        self.pending.clear()
