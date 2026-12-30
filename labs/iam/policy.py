"""Educational authorization policy; never trust identities provided by clients."""

from dataclasses import dataclass

# Actions represent local mock operations, not actual provider credentials.
PERMISSIONS = {
    "viewer": frozenset({"read_draft"}),
    "editor": frozenset({"read_draft", "edit_draft"}),
    "admin": frozenset({"read_draft", "edit_draft", "manage_members"}),
}


@dataclass(frozen=True)
class Principal:
    user_id: str
    tenant_id: str
    roles: frozenset[str]


@dataclass(frozen=True)
class Resource:
    tenant_id: str


def can_access(principal: Principal | None, resource: Resource, action: str) -> bool:
    """Return a default-deny decision for a *verified* principal and resource."""
    if principal is None:
        return False
    if not principal.user_id or not principal.tenant_id or not resource.tenant_id:
        return False
    if principal.tenant_id != resource.tenant_id:
        return False
    if not isinstance(action, str) or not action:
        return False
    return any(action in PERMISSIONS.get(role, frozenset()) for role in principal.roles)
