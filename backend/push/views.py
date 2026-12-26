"""The installable app (manifest and icons, from the school profile) and parents' notification devices."""

import io
from urllib.parse import urlsplit

from django.http import Http404, HttpResponse, JsonResponse
from django.views.decorators.http import require_safe
from drf_spectacular.utils import extend_schema
from PIL import Image, ImageDraw, ImageFont
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.models import SchoolProfile
from portal.views import PARENT

from . import keys, service
from .models import PushSubscription

# The server posts to whatever address a browser registers, so only real push services are accepted.
PUSH_HOSTS = ("fcm.googleapis.com", "push.services.mozilla.com", "push.apple.com", "notify.windows.com")
MAX_DEVICES = 10
ICON_SIZES = (180, 192, 512)


@require_safe
def manifest(request):
    school = SchoolProfile.get()
    icons = [{"src": f"/api/v1/app/icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png", "purpose": purpose}
             for size in (192, 512) for purpose in ("any", "maskable")]
    response = JsonResponse({
        "id": "/parent", "name": school.name, "short_name": school.name if len(school.name) <= 12 else school.short_code,
        "start_url": "/parent", "scope": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": school.brand_colour, "icons": icons,
    }, content_type="application/manifest+json")
    response["Cache-Control"] = "public, max-age=300"
    return response


def _logo(school, size):
    """The school's logo on white, or its initial on the school colour. Kept inside the maskable safe area."""
    if school.logo:
        try:
            with school.logo.open("rb") as f:
                logo = Image.open(f).convert("RGBA")
            logo.thumbnail((int(size * 0.72),) * 2)
            icon = Image.new("RGBA", (size, size), "white")
            icon.alpha_composite(logo, ((size - logo.width) // 2, (size - logo.height) // 2))
            return icon.convert("RGB")
        except (OSError, ValueError):
            pass  # unreadable picture: fall back to the initial
    icon = Image.new("RGB", (size, size), school.brand_colour)
    ImageDraw.Draw(icon).text((size / 2, size / 2), school.name[:1].upper(), fill="white", anchor="mm",
                              font=ImageFont.load_default(size * 0.55))
    return icon


@require_safe
def icon(request, size):
    if size not in ICON_SIZES:
        raise Http404("No such icon")
    out = io.BytesIO()
    _logo(SchoolProfile.get(), size).save(out, format="PNG")
    response = HttpResponse(out.getvalue(), content_type="image/png")
    response["Cache-Control"] = "public, max-age=3600"
    return response


class SubscriptionKeysSerializer(serializers.Serializer):
    p256dh = serializers.RegexField(r"^[A-Za-z0-9_-]{80,100}=?$")
    auth = serializers.RegexField(r"^[A-Za-z0-9_-]{16,48}={0,2}$")


class SubscriptionSerializer(serializers.Serializer):
    endpoint = serializers.URLField(max_length=500)
    keys = SubscriptionKeysSerializer()

    def validate_endpoint(self, value):
        parts = urlsplit(value)
        host = parts.hostname or ""
        if parts.scheme != "https" or not any(host == h or host.endswith(f".{h}") for h in PUSH_HOSTS):
            raise serializers.ValidationError("Not a known push service.")
        return value


class EndpointSerializer(serializers.Serializer):
    endpoint = serializers.CharField(max_length=500)


class PublicKeySerializer(serializers.Serializer):
    public_key = serializers.CharField()


@extend_schema(methods=["GET"], responses=PublicKeySerializer)
@extend_schema(methods=["POST"], request=SubscriptionSerializer, responses={204: None})
@extend_schema(methods=["DELETE"], request=EndpointSerializer, responses={204: None})
@api_view(["GET", "POST", "DELETE"])
@permission_classes(PARENT)
def subscriptions(request):
    """Turn app notifications on (POST) or off (DELETE) for the device in use."""
    if request.method == "GET":
        return Response({"public_key": keys.public_key()})
    if request.method == "DELETE":
        data = EndpointSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        PushSubscription.objects.filter(user=request.user, endpoint=data.validated_data["endpoint"]).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    data = SubscriptionSerializer(data=request.data)
    data.is_valid(raise_exception=True)
    endpoint, device = data.validated_data["endpoint"], data.validated_data["keys"]
    existing = PushSubscription.objects.filter(endpoint=endpoint).first()
    # A shared phone belongs to whoever is signed in now; drop what was queued for the parent before.
    if existing and existing.user_id != request.user.pk:
        existing.delete()
        existing = None
    subscription, created = PushSubscription.objects.update_or_create(
        endpoint=endpoint, defaults={"user": request.user, "p256dh": device["p256dh"], "auth": device["auth"]})
    if created:
        service.welcome(subscription)
        old = PushSubscription.objects.filter(user=request.user).order_by("-created_at", "-pk")[MAX_DEVICES:]
        PushSubscription.objects.filter(pk__in=[s.pk for s in old]).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
