"""Custom security middleware adding defense-in-depth HTTP headers."""


class SecurityHeadersMiddleware:
    """Apply strict Permissions-Policy and safe caching headers on sensitive routes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        response.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
        )
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")

        # Prevent caching of admin dashboard and private document endpoints
        path = request.path or ""
        if path.startswith("/dashboard/") or path.startswith("/admin/") or "/download/" in path:
            response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response["Pragma"] = "no-cache"

        return response
