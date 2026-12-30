/**
 * Secure Modal Document Viewer
 * - PDF: Renders pages via PDF.js when available, falling back cleanly to same-origin iframe.
 * - DOCX: Converts to readable sanitized HTML preview using Mammoth.js.
 * - Images (JPG/PNG/WEBP): High-resolution responsive display.
 */
document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("doc-modal");
  if (!modal) return;

  const titleEl = document.getElementById("doc-modal-title");
  const subtitleEl = document.getElementById("doc-modal-subtitle");
  const bodyEl = document.getElementById("doc-modal-body");
  const downloadBtn = document.getElementById("doc-modal-download");
  const closeTriggers = modal.querySelectorAll("[data-doc-close]");

  let lastFocusedEl = null;

  const showLoading = (label = "Loading document preview...") => {
    bodyEl.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "doc-viewer-loading";
    const spinner = document.createElement("div");
    spinner.className = "spinner";
    const text = document.createElement("p");
    text.textContent = label;
    wrap.appendChild(spinner);
    wrap.appendChild(text);
    bodyEl.appendChild(wrap);
  };

  const showError = (msg) => {
    bodyEl.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "doc-viewer-loading";
    const p = document.createElement("p");
    p.textContent = msg;
    wrap.appendChild(p);
    bodyEl.appendChild(wrap);
  };

  const renderPDF = async (viewUrl, title) => {
    if (window.pdfjsLib) {
      try {
        if (window.pdfjsLib.GlobalWorkerOptions) {
          window.pdfjsLib.GlobalWorkerOptions.workerSrc =
            "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
        }
        const pdf = await window.pdfjsLib.getDocument(viewUrl).promise;
        const container = document.createElement("div");
        container.className = "pdf-pages-container";

        for (let pageNum = 1; pageNum <= pdf.numPages; pageNum += 1) {
          const page = await pdf.getPage(pageNum);
          const viewport = page.getViewport({ scale: 1.55 });
          const canvas = document.createElement("canvas");
          const ctx = canvas.getContext("2d");
          canvas.width = viewport.width;
          canvas.height = viewport.height;
          canvas.setAttribute("aria-label", `${title} — page ${pageNum}`);
          container.appendChild(canvas);
          await page.render({ canvasContext: ctx, viewport }).promise;
        }
        bodyEl.innerHTML = "";
        bodyEl.appendChild(container);
        return;
      } catch (_err) {
        // Gracefully fall back to native browser PDF viewer iframe
      }
    }

    const iframe = document.createElement("iframe");
    iframe.className = "doc-viewer-frame";
    iframe.src = viewUrl;
    iframe.title = title;
    iframe.setAttribute("loading", "eager");
    bodyEl.innerHTML = "";
    bodyEl.appendChild(iframe);
  };

  const renderDOCX = async (viewUrl) => {
    if (!window.mammoth) {
      showError("DOCX preview library could not load. Please use the Download button above.");
      return;
    }
    try {
      const resp = await fetch(viewUrl, { credentials: "same-origin" });
      if (!resp.ok) throw new Error("Failed to fetch document");
      const buffer = await resp.arrayBuffer();
      const result = await window.mammoth.convertToHtml({ arrayBuffer: buffer });

      // Parse HTML and strip any potentially unsafe script/event tags defensively
      const parser = new DOMParser();
      const parsed = parser.parseFromString(result.value, "text/html");
      parsed.querySelectorAll("script, iframe, object, embed, style").forEach((n) => n.remove());
      parsed.querySelectorAll("*").forEach((el) => {
        [...el.attributes].forEach((attr) => {
          if (attr.name.toLowerCase().startsWith("on")) {
            el.removeAttribute(attr.name);
          }
        });
      });

      const docWrap = document.createElement("article");
      docWrap.className = "doc-viewer-docx";
      docWrap.append(...parsed.body.childNodes);
      bodyEl.innerHTML = "";
      bodyEl.appendChild(docWrap);
    } catch (_err) {
      showError("Unable to render DOCX preview. You can still download the original file.");
    }
  };

  const renderImage = (viewUrl, title) => {
    const img = document.createElement("img");
    img.className = "doc-viewer-image";
    img.src = viewUrl;
    img.alt = title;
    img.onload = () => {
      bodyEl.innerHTML = "";
      bodyEl.appendChild(img);
    };
    img.onerror = () => {
      showError("Unable to load image preview.");
    };
  };

  const openModal = ({ title, subtitle, viewUrl, downloadUrl, docType }) => {
    lastFocusedEl = document.activeElement;
    titleEl.textContent = title || "Document Preview";
    subtitleEl.textContent = subtitle || (docType || "").toUpperCase();
    downloadBtn.href = downloadUrl || viewUrl;

    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    showLoading();

    const type = (docType || "").toLowerCase();
    if (type === "pdf") {
      renderPDF(viewUrl, title);
    } else if (type === "docx") {
      renderDOCX(viewUrl);
    } else if (["jpg", "jpeg", "png", "webp"].includes(type)) {
      renderImage(viewUrl, title);
    } else {
      showError("Preview not available for this file type. Use Download to save it.");
    }

    const closeBtn = modal.querySelector(".doc-modal-close");
    if (closeBtn) closeBtn.focus();
  };

  const closeModal = () => {
    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    bodyEl.innerHTML = "";
    if (lastFocusedEl && typeof lastFocusedEl.focus === "function") {
      lastFocusedEl.focus();
    }
  };

  document.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-doc-view]");
    if (!trigger) return;
    event.preventDefault();

    openModal({
      title: trigger.getAttribute("data-doc-title"),
      subtitle: trigger.getAttribute("data-doc-subtitle"),
      viewUrl: trigger.getAttribute("data-doc-view"),
      downloadUrl: trigger.getAttribute("data-doc-download"),
      docType: trigger.getAttribute("data-doc-type"),
    });
  });

  closeTriggers.forEach((btn) => btn.addEventListener("click", closeModal));

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && modal.classList.contains("is-open")) {
      closeModal();
    }
  });
});
