from __future__ import annotations

from django.contrib.auth import get_user_model, login


class GuestAutoLoginMiddleware:
    """
    Ensure there is an authenticated user for API requests without
    requiring a frontend auth flow. Creates/uses a 'guest' user and
    logs it into the current session if unauthenticated.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            User = get_user_model()
            guest, _ = User.objects.get_or_create(
                username="guest",
                defaults={"email": "guest@example.com"},
            )
            if not guest.has_usable_password():
                # Ensure unusable password for safety (no login via credentials)
                guest.set_unusable_password()
                guest.save(update_fields=["password"])
            login(request, guest, backend="django.contrib.auth.backends.ModelBackend")
        return self.get_response(request)


