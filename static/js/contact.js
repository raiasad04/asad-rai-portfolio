/**
 * Contact Form AJAX handler with CSRF protection and clear inline feedback.
 */
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("portfolio-contact-form");
  if (!form) return;

  const submitBtn = document.getElementById("contact-submit-btn");
  const alertBox = document.getElementById("contact-alert");

  const setAlert = (text, isError = false) => {
    if (!alertBox) return;
    alertBox.hidden = false;
    alertBox.textContent = text;
    alertBox.className = isError ? "form-alert form-alert--error" : "form-alert";
  };

  const clearFieldErrors = () => {
    form.querySelectorAll(".form-error").forEach((el) => el.remove());
  };

  const showFieldErrors = (errors) => {
    Object.entries(errors || {}).forEach(([fieldName, msgs]) => {
      const input = form.querySelector(`[name="${fieldName}"]`);
      if (!input) return;
      const errEl = document.createElement("span");
      errEl.className = "form-error";
      errEl.textContent = Array.isArray(msgs) ? msgs[0] : String(msgs);
      input.insertAdjacentElement("afterend", errEl);
    });
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFieldErrors();
    if (alertBox) alertBox.hidden = true;

    const originalLabel = submitBtn ? submitBtn.innerHTML : "";
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = "Sending...";
    }

    try {
      const formData = new FormData(form);
      const csrfToken = formData.get("csrfmiddlewaretoken") || "";

      const response = await fetch(form.action, {
        method: "POST",
        body: formData,
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": String(csrfToken),
          Accept: "application/json",
        },
        credentials: "same-origin",
      });

      const data = await response.json();

      if (response.ok && data.ok) {
        setAlert(data.message || "Your message has been sent successfully!", false);
        form.reset();
        if (window.showToast) {
          window.showToast(data.message || "Message sent!", false);
        }
      } else if (data.errors) {
        showFieldErrors(data.errors);
        setAlert("Please correct the highlighted fields and try again.", true);
      } else {
        setAlert(data.error || "Unable to send your message right now. Please try again.", true);
      }
    } catch (_err) {
      setAlert("Network error while sending your message. Please try again.", true);
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalLabel;
      }
    }
  });
});
