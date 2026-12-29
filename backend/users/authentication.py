from drf_spectacular.contrib.rest_framework_simplejwt import SimpleJWTScheme
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication


class StaffJWTAuthentication(JWTAuthentication):
    """JWT sign-in that lets someone with a temporary password do nothing but replace it.

    Views they need for that set `allow_temporary_password = True`. Public pages stay open.
    """

    def authenticate(self, request):
        result = super().authenticate(request)
        if result is None or not result[0].must_change_password:
            return result
        view = request.parser_context.get("view")
        if getattr(view, "allow_temporary_password", False):
            return result
        if view is not None and any(isinstance(p, AllowAny) for p in view.get_permissions()):
            return result
        raise PermissionDenied("Choose your own password before you continue.", code="password_change_required")


class StaffJWTScheme(SimpleJWTScheme):
    target_class = StaffJWTAuthentication
