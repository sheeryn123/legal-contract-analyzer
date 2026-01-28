from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog


async def log_action(
    db: AsyncSession,
    user_id: Optional[int],
    action: str,
    resource_type: str,
    resource_id: Optional[int] = None,
    details: Optional[dict] = None,
    ip_address: Optional[str] = None,
) -> AuditLog:
    audit_entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
    )
    db.add(audit_entry)
    await db.flush()
    return audit_entry


class AuditActions:
    # Auth
    USER_LOGIN = "user.login"
    USER_REGISTER = "user.register"
    USER_LOGOUT = "user.logout"

    # Contracts
    CONTRACT_UPLOAD = "contract.upload"
    CONTRACT_DELETE = "contract.delete"
    CONTRACT_VIEW = "contract.view"
    CONTRACT_UPDATE = "contract.update"
    CONTRACT_ANALYZE = "contract.analyze"
    CONTRACT_COMPARE = "contract.compare"
    CONTRACT_EXPORT = "contract.export"

    # Teams
    TEAM_CREATE = "team.create"
    TEAM_UPDATE = "team.update"
    TEAM_DELETE = "team.delete"
    TEAM_MEMBER_ADD = "team.member.add"
    TEAM_MEMBER_REMOVE = "team.member.remove"
    TEAM_MEMBER_ROLE_CHANGE = "team.member.role_change"

    # Risk Rules
    RISK_RULE_CREATE = "risk_rule.create"
    RISK_RULE_UPDATE = "risk_rule.update"
    RISK_RULE_DELETE = "risk_rule.delete"

    # Reports
    REPORT_GENERATE = "report.generate"
