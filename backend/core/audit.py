from rest_framework.throttling import BaseThrottle

from .models import AuditLog


def client_ip(request):
    """The address our own proxy saw. Earlier entries of X-Forwarded-For are sent by the client and can be faked."""
    if request is None:
        return None
    return BaseThrottle().get_ident(request) or None


def record(request, action, obj, **details):
    """Write an audit entry for `obj`. `request` may be None for system actions."""
    user = getattr(request, "user", None)
    actor = user if user is not None and user.is_authenticated else None
    return AuditLog.objects.create(
        actor=actor,
        action=action,
        object_type=obj._meta.label_lower,
        object_id=str(obj.pk),
        object_repr=str(obj)[:200],
        details=details,
        ip_address=client_ip(request),
    )
