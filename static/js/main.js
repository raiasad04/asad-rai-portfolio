/**
 * Main portfolio bootstrapper — initializes icons, filters, toasts, and modules.
 */
document.addEventListener("DOMContentLoaded", () => {
  // Initialize Lucide icons globally
  if (window.lucide && typeof window.lucide.createIcons === "function") {
    window.lucide.createIcons();
  }

  // Category filter pills (Certificates & Internships)
  document.querySelectorAll("[data-filter-group]").forEach((group) => {
    const targetSelector = group.getAttribute("data-filter-target");
    if (!targetSelector) return;

    const buttons = group.querySelectorAll("[data-filter-value]");
    const items = document.querySelectorAll(targetSelector);

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const value = btn.getAttribute("data-filter-value");
        buttons.forEach((b) => {
          b.classList.toggle("is-active", b === btn);
          b.setAttribute("aria-pressed", String(b === btn));
        });

        items.forEach((item) => {
          const itemCat = item.getAttribute("data-category") || "";
          const show = value === "all" || itemCat === value;
          item.classList.toggle("is-filtered-out", !show);
        });
      });
    });
  });

  // Gentle unconfigured WhatsApp fallback (avoids dead link when number is not yet set)
  document.querySelectorAll('[data-whatsapp-unconfigured="true"]').forEach((el) => {
    el.addEventListener("click", (e) => {
      e.preventDefault();
      showToast(
        "WhatsApp number can be configured in the Admin Dashboard. Feel free to use the Contact form below!",
        false
      );
      const contactSection = document.getElementById("contact");
      if (contactSection) {
        contactSection.scrollIntoView({ behavior: "smooth" });
      }
    });
  });
});

/**
 * Display a dismissible glassmorphic toast message safely via textContent.
 */
window.showToast = function showToast(message, isError = false) {
  let region = document.getElementById("toast-region");
  if (!region) {
    region = document.createElement("div");
    region.id = "toast-region";
    region.className = "toast-region";
    region.setAttribute("aria-live", "polite");
    document.body.appendChild(region);
  }

  const toast = document.createElement("div");
  toast.className = isError ? "toast toast--error" : "toast";
  toast.setAttribute("role", "status");
  toast.textContent = message;
  region.appendChild(toast);

  window.setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(10px)";
    toast.style.transition = "all 260ms ease";
    window.setTimeout(() => toast.remove(), 280);
  }, 4800);
};
