/**
 * Scroll Animations Engine — GSAP + ScrollTrigger with lightweight IntersectionObserver fallback.
 * Strictly honors prefers-reduced-motion.
 */
document.addEventListener("DOMContentLoaded", () => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const bodyAllowsAnim = document.body.getAttribute("data-animations") !== "false";

  if (reducedMotion || !bodyAllowsAnim) {
    return;
  }

  document.documentElement.classList.add("js-animate");

  const useGSAP = Boolean(window.gsap && window.ScrollTrigger);

  if (useGSAP) {
    const { gsap, ScrollTrigger } = window;
    gsap.registerPlugin(ScrollTrigger);

    // Hero entrance choreography (runs once immediately)
    const heroItems = document.querySelectorAll(".hero-entrance");
    if (heroItems.length) {
      gsap.from(heroItems, {
        y: 26,
        opacity: 0,
        duration: 0.82,
        stagger: 0.08,
        ease: "power3.out",
        clearProps: "transform,opacity",
      });
    }

    // Subtle scroll parallax on hero portrait aura
    const aura = document.querySelector(".hero-aura");
    if (aura) {
      gsap.to(aura, {
        y: 54,
        scale: 1.08,
        ease: "none",
        scrollTrigger: {
          trigger: "#home",
          start: "top top",
          end: "bottom top",
          scrub: true,
        },
      });
    }

    // Section headers & cards staggered reveals
    document.querySelectorAll("main section").forEach((section) => {
      const reveals = section.querySelectorAll(".reveal-item");
      if (!reveals.length) return;

      gsap.fromTo(
        reveals,
        { opacity: 0, y: 26 },
        {
          opacity: 1,
          y: 0,
          duration: 0.68,
          stagger: 0.08,
          ease: "power2.out",
          clearProps: "transform",
          scrollTrigger: {
            trigger: section,
            start: "top 82%",
            once: true,
          },
          onStart: () => {
            reveals.forEach((el) => el.classList.add("is-revealed"));
          },
        }
      );
    });

    // Animated timeline vertical progress bars
    document.querySelectorAll(".timeline").forEach((timeline) => {
      const progressLine = timeline.querySelector(".timeline-progress");
      if (!progressLine) return;

      gsap.to(progressLine, {
        height: "100%",
        ease: "none",
        scrollTrigger: {
          trigger: timeline,
          start: "top 75%",
          end: "bottom 65%",
          scrub: 0.4,
        },
      });
    });
  } else if ("IntersectionObserver" in window) {
    // Graceful CSS fallback if external GSAP CDN is unavailable offline
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-revealed");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );

    document.querySelectorAll(".reveal-item").forEach((el) => observer.observe(el));

    // Fill timeline lines smoothly
    document.querySelectorAll(".timeline-progress").forEach((line) => {
      line.style.height = "100%";
      line.style.transition = "height 1.1s ease";
    });
  } else {
    document.querySelectorAll(".reveal-item").forEach((el) => el.classList.add("is-revealed"));
  }
});
