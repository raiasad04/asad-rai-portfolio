/**
 * Circular Rotating Skills Orbit Layout Engine.
 * Evenly distributes inner and outer orbital skill badges around the hero
 * portrait, updating radius responsively on resize without colliding labels.
 */
document.addEventListener("DOMContentLoaded", () => {
  const stage = document.getElementById("hero-stage");
  if (!stage) return;

  const positionRing = (selector, radiusVarName, startOffsetDeg) => {
    const nodes = stage.querySelectorAll(selector);
    if (!nodes.length) return;

    const styles = window.getComputedStyle(stage);
    const radiusPx = styles.getPropertyValue(radiusVarName).trim() || "190px";
    const step = 360 / nodes.length;

    nodes.forEach((node, index) => {
      const angle = startOffsetDeg + index * step;
      node.style.setProperty("--angle", `${angle.toFixed(2)}deg`);
      node.style.setProperty("--radius", radiusPx);
    });
  };

  const layoutAll = () => {
    positionRing(".orbit-layer--inner .orbit-node", "--inner-radius", -90);
    positionRing(".orbit-layer--outer .orbit-node", "--outer-radius", -67.5);
  };

  layoutAll();

  let resizeTimer = null;
  window.addEventListener(
    "resize",
    () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(layoutAll, 120);
    },
    { passive: true }
  );
});
