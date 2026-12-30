"""Contact submission endpoint with rate limiting, spam protection, and email alerts."""
import hashlib
import logging

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from apps.contact.forms import ContactForm
from apps.core.models import WebsiteSettings

logger = logging.getLogger(__name__)


def _client_ip(request) -> str:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def _is_rate_limited(ip: str, limit: int = 5, window_seconds: int = 600) -> bool:
    key = f"contact_rl_{hashlib.sha256(ip.encode()).hexdigest()[:20]}"
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, window_seconds)
    return False


def _is_ajax(request) -> bool:
    return request.headers.get("X-Requested-With") == "XMLHttpRequest" or (
        "application/json" in (request.headers.get("Accept") or "")
    )


def _send_admin_notification(contact_msg) -> bool:
    """Send an email notification to the configured admin email (never leaks credentials)."""
    site_settings = WebsiteSettings.get_solo()
    recipient = getattr(settings, "ADMIN_NOTIFICATION_EMAIL", "") or site_settings.contact_email
    if not recipient:
        return False

    try:
        subject = f"[Portfolio Contact] {contact_msg.subject}"
        body = (
            f"New message submitted on {site_settings.site_name} portfolio:\n\n"
            f"Name: {contact_msg.full_name}\n"
            f"Email: {contact_msg.email}\n"
            f"Subject: {contact_msg.subject}\n\n"
            f"Message:\n{contact_msg.message}\n"
        )
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
        return True
    except Exception as exc:
        logger.warning("Contact notification email failed: %s", exc)
        return False


@require_POST
def submit_contact(request):
    """Validate, rate-limit, persist, and notify on contact form submissions."""
    ip = _client_ip(request)

    if _is_rate_limited(ip):
        error_msg = "Too many messages sent recently. Please wait a few minutes and try again."
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": error_msg}, status=429)
        messages.error(request, error_msg)
        return redirect("/#contact")

    form = ContactForm(request.POST)
    if not form.is_valid():
        if _is_ajax(request):
            return JsonResponse({"ok": False, "errors": form.errors}, status=400)
        messages.error(request, "Please check the highlighted fields and try again.")
        return redirect("/#contact")

    # Honeypot check — silently pretend success to confuse spam bots
    if (form.cleaned_data.get("website") or "").strip():
        ok_msg = "Thank you! Your message has been received."
        if _is_ajax(request):
            return JsonResponse({"ok": True, "message": ok_msg})
        messages.success(request, ok_msg)
        return redirect("/#contact")

    contact_msg = form.save(commit=False)
    if ip and ip != "unknown":
        try:
            contact_msg.ip_address = ip
        except Exception:
            contact_msg.ip_address = None
    contact_msg.user_agent = (request.META.get("HTTP_USER_AGENT") or "")[:255]
    contact_msg.save()

    sent = _send_admin_notification(contact_msg)
    if sent:
        contact_msg.email_notification_sent = True
        contact_msg.save(update_fields=["email_notification_sent"])

    ok_msg = "Thank you for reaching out! Your message has been sent successfully."
    if _is_ajax(request):
        return JsonResponse({"ok": True, "message": ok_msg})
    messages.success(request, ok_msg)
    return redirect("/#contact")
