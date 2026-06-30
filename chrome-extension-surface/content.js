// content.js - Local Manga & Manhua Translator
(function() {
  if (window.hasMangaTranslatorInjected) return;
  window.hasMangaTranslatorInjected = true;

  // Style injection for glassmorphic sidebar and UI components
  const style = document.createElement("style");
style.textContent = `
#manga-translator-sidebar {
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  user-select: none;
  -webkit-user-select: none;
}

.mt-sidebar {
  position: fixed;
  top: 50%;
  right: 20px;
  transform: translateY(-50%) translateX(0);
  width: 210px;
  background: rgba(20, 20, 25, 0.85);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 14px;
  padding: 16px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.6);
  transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.3s ease;
  z-index: 2147483647;
}

.mt-sidebar.collapsed {
  transform: translateY(-50%) translateX(calc(100% + 20px));
  box-shadow: none;
}

.mt-toggle-tab {
  position: absolute;
  left: -40px;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  background: rgba(20, 20, 25, 0.85);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-right: none;
  border-radius: 8px 0 0 8px;
  color: #ffffff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  box-shadow: -5px 5px 15px rgba(0, 0, 0, 0.3);
  transition: all 0.2s ease;
}

.mt-toggle-tab:hover {
  background: rgba(30, 30, 40, 0.95);
  color: #a5b4fc;
}

.mt-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.mt-title {
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.8px;
  background: linear-gradient(90deg, #818cf8, #c084fc);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  text-transform: uppercase;
}

.mt-label {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.7);
  font-weight: 500;
}

.mt-value {
  font-size: 12px;
  font-weight: 700;
  width: 22px;
  text-align: center;
}

.mt-lang-toggle {
  display: flex;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.08);
  padding: 2px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.mt-toggle-btn {
  background: none;
  border: none;
  color: rgba(255, 255, 255, 0.5);
  padding: 4px 8px;
  font-size: 10px;
  font-weight: 700;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.mt-toggle-btn.active {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.25);
}

.mt-font-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}

.mt-circle-btn {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #ffffff;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
  transition: all 0.2s ease;
}

.mt-circle-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: scale(1.08);
}

.mt-action-btn {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: #ffffff;
  border: none;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 4px 12px rgba(79, 70, 229, 0.35);
  text-align: center;
  width: 100%;
}

.mt-action-btn:hover {
  filter: brightness(1.15);
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(79, 70, 229, 0.45);
}

.mt-action-btn:active {
  transform: translateY(0);
}

.mt-action-btn.loading {
  background: linear-gradient(135deg, #4b5563, #374151);
  box-shadow: none;
  cursor: not-allowed;
}

/* Tiny Hover Translate Badge for images */
.mt-image-trigger {
  position: absolute;
  z-index: 2147483640;
  background: rgba(20, 20, 25, 0.9);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 6px;
  color: #ffffff;
  padding: 6px 10px;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
  transition: all 0.2s ease, opacity 0.2s ease;
  display: flex;
  align-items: center;
  gap: 4px;
  opacity: 0;
  pointer-events: none;
  border-color: rgba(255, 255, 255, 0.1);
}

.mt-image-trigger.visible {
  opacity: 1;
  pointer-events: auto;
}

.mt-image-trigger:hover {
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  border-color: rgba(255, 255, 255, 0.3);
  transform: translateY(-1px);
}

.mt-image-overlay {
  position: fixed;
  pointer-events: none;
  z-index: 2147483630;
  overflow: hidden;
}

.mt-scrub-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.mt-translation-block {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 1.2;
  font-family: 'Comic Sans MS', 'Arial', sans-serif;
  font-weight: 700;
  overflow: hidden;
  word-break: break-word;
  pointer-events: auto;
  cursor: default;
}

/* Auto Translate Toggle Switch Styles */
.mt-switch-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.mt-switch {
  position: relative;
  display: inline-block;
  width: 36px;
  height: 20px;
}
.mt-switch input {
  display: none;
}
.mt-slider {
  position: absolute;
  cursor: pointer;
  top: 0; left: 0; right: 0; bottom: 0;
  background-color: rgba(255, 255, 255, 0.15);
  transition: .2s;
  border-radius: 20px;
}
.mt-slider::before {
  position: absolute;
  content: "";
  height: 14px;
  width: 14px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  transition: .2s;
  border-radius: 50%;
}
input:checked + .mt-slider {
  background-color: #7c3aed;
}
input:checked + .mt-slider::before {
  transform: translateX(16px);
}
`;
document.head.appendChild(style);

// State tracking variables
let activeTargetImage = null;
let hideTimeout = null;
let currentLanguage = "jp"; // "jp" or "cn"
let currentFontSize = 24; // absolute font size, default 24
let reRenderDebounce = null;

// Map to store processed image states: key (img src) -> { originalSrc, isTranslated, isLoading, language, fontSize, ocrResults, overlayElement, resizeObserver }
const imageStates = new Map();

// Viewport-aware Auto-Translation State Variables
let autoTranslateEnabled = false;
let pageIntersectionObserver = null;
let domMutationObserver = null;
const autoTranslateTimers = new Map();

// Helper: Get stable string key for imageStates from an img element (strips query params & hash)
function getImgKey(img) {
  return (img.src || "").split('?')[0].split('#')[0];
}

// Helper: Reposition overlay using position:fixed + direct viewport coordinates.
// Using fixed positioning makes the overlay completely independent of any parent container
// transforms, overflow:hidden, nested scroll, or framework-managed layout (e.g. MangaDex React).
function repositionOverlay(img, overlay) {
  const rect = img.getBoundingClientRect();
  overlay.style.top    = `${rect.top}px`;
  overlay.style.left   = `${rect.left}px`;
  overlay.style.width  = `${rect.width}px`;
  overlay.style.height = `${rect.height}px`;
}

// Helper: Draw solid colors over the speech bubble locations on canvas mask
function drawCanvasMask(img, overlay, ocrResults) {
  const canvas = overlay.querySelector(".mt-scrub-canvas");
  if (!canvas) return;
  canvas.width = img.offsetWidth;
  canvas.height = img.offsetHeight;
  const ctx = canvas.getContext("2d");

  const scaleX = img.offsetWidth / img.naturalWidth;
  const scaleY = img.offsetHeight / img.naturalHeight;

  ocrResults.forEach(res => {
    if (!res.box || res.box.length < 3) return;
    const bg = res.background_color || [255, 255, 255];
    ctx.fillStyle = `rgb(${bg[0]}, ${bg[1]}, ${bg[2]})`;

    ctx.beginPath();
    ctx.moveTo(res.box[0][0] * scaleX, res.box[0][1] * scaleY);
    for (let i = 1; i < res.box.length; i++) {
      ctx.lineTo(res.box[i][0] * scaleX, res.box[i][1] * scaleY);
    }
    ctx.closePath();
    ctx.fill();
  });
}

// Helper: Dynamically scale translation text blocks based on current layout bounds and font adjustment slider
function applyFontScaling(img, overlay, ocrResults, size) {
  const currentScaleY = img.offsetHeight / img.naturalHeight;
  const fontScale = currentScaleY * (size / 24);
  
  overlay.querySelectorAll(".mt-translation-block").forEach(block => {
    const baseSize = parseFloat(block.dataset.baseFontSize);
    block.style.fontSize = `${baseSize * fontScale}px`;
  });
}

// Helper: Construct client-side text overlays and canvas mask
function createTranslationOverlay(img, ocrResults, state) {
  // No need to modify parent position — overlay uses position:fixed, always viewport-anchored

  const overlay = document.createElement("div");
  overlay.className = "mt-image-overlay";

  const canvas = document.createElement("canvas");
  canvas.className = "mt-scrub-canvas";
  overlay.appendChild(canvas);

  repositionOverlay(img, overlay);
  drawCanvasMask(img, overlay, ocrResults);

  const naturalWidth = img.naturalWidth;
  const naturalHeight = img.naturalHeight;

  ocrResults.forEach(res => {
    if (!res.box || res.box.length < 3) return;
    const xs = res.box.map(pt => pt[0]);
    const ys = res.box.map(pt => pt[1]);
    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);
    const boxW = maxX - minX;
    const boxH = maxY - minY;

    const pctLeft = (minX / naturalWidth) * 100;
    const pctTop = (minY / naturalHeight) * 100;
    const pctWidth = (boxW / naturalWidth) * 100;
    const pctHeight = (boxH / naturalHeight) * 100;

    const bg = res.background_color || [255, 255, 255];
    const luminance = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2];
    const textColor = luminance > 127.5 ? "#000000" : "#ffffff";

    const block = document.createElement("div");
    block.className = "mt-translation-block";
    block.style.left = `${pctLeft}%`;
    block.style.top = `${pctTop}%`;
    block.style.width = `${pctWidth}%`;
    block.style.height = `${pctHeight}%`;
    block.style.color = textColor;

    const baseFontSize = res.font_size || 24;
    block.dataset.baseFontSize = baseFontSize;

    const span = document.createElement("span");
    span.innerText = res.translation || "";
    block.appendChild(span);

    // Attach native DOM tooltip events
    block.addEventListener("mouseenter", () => {
      document.getElementById("mt-tooltip-original").innerText = res.text || "";
      document.getElementById("mt-tooltip-trans").innerText = res.translation || "";
      document.getElementById("mt-tooltip-size").innerText = `${block.style.fontSize}`;
      tooltip.style.display = "block";
    });

    block.addEventListener("mousemove", (ev) => {
      tooltip.style.left = `${ev.clientX + window.scrollX + 15}px`;
      tooltip.style.top = `${ev.clientY + window.scrollY + 15}px`;
    });

    block.addEventListener("mouseleave", () => {
      tooltip.style.display = "none";
    });

    overlay.appendChild(block);
  });

  applyFontScaling(img, overlay, ocrResults, state.fontSize);
  img.insertAdjacentElement("afterend", overlay);

  // ResizeObserver to handle reflows
  const resizeObserver = new ResizeObserver(() => {
    repositionOverlay(img, overlay);
    drawCanvasMask(img, overlay, ocrResults);
    applyFontScaling(img, overlay, ocrResults, state.fontSize);
  });
  resizeObserver.observe(img);
  state.resizeObserver = resizeObserver;

  return overlay;
}

// Scroll listener: reposition all active fixed overlays so they track images as the page scrolls
// Uses requestAnimationFrame to batch updates and avoid layout thrashing
let scrollRAF = null;
window.addEventListener("scroll", () => {
  if (scrollRAF) return;
  scrollRAF = requestAnimationFrame(() => {
    scrollRAF = null;
    for (const [key, state] of imageStates.entries()) {
      if (!state.isTranslated || !state.overlayElement) continue;
      // Find the img element that matches this key to reposition the overlay
      const img = document.querySelector(`img[src="${key}"], img[src^="${key}"]`);
      if (img) {
        repositionOverlay(img, state.overlayElement);
      }
    }
  });
}, { passive: true, capture: true });

// Create & Inject Floating Panel Container
const sidebar = document.createElement("div");
sidebar.id = "manga-translator-sidebar";
sidebar.className = "mt-sidebar collapsed";
sidebar.innerHTML = `
  <div class="mt-toggle-tab" id="mt-sidebar-toggle">🌐</div>
  <div style="display: flex; flex-direction: column; gap: 14px;">
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <span class="mt-title">Manga Translate</span>
    </div>
    
    <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px; display: flex; flex-direction: column; gap: 8px;">
      <span class="mt-label">Language:</span>
      <div class="mt-lang-toggle">
        <button id="mt-lang-jp" class="mt-toggle-btn active" style="flex: 1;">JP</button>
        <button id="mt-lang-cn" class="mt-toggle-btn" style="flex: 1;">CN</button>
        <button id="mt-lang-es" class="mt-toggle-btn" style="flex: 1;">ES</button>
      </div>
    </div>

    <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px; display: flex; flex-direction: column; gap: 4px;">
      <div class="mt-switch-row">
        <span class="mt-label">Auto Translate</span>
        <label class="mt-switch">
          <input type="checkbox" id="mt-auto-toggle" />
          <span class="mt-slider"></span>
        </label>
      </div>
      <div id="mt-auto-status" style="font-size: 9px; color: rgba(255,255,255,0.35);">
        Off — hover an image to translate manually
      </div>
    </div>
    
    <div style="display: flex; flex-direction: column; gap: 8px;">
      <span class="mt-label">Font Size: <span id="mt-font-val" style="font-weight: 700; color: #a5b4fc; float: right;">24</span></span>
      <input type="range" id="mt-font-slider" min="10" max="48" value="24" style="
        width: 100%;
        accent-color: #7c3aed;
        background: rgba(255,255,255,0.1);
        border-radius: 4px;
        height: 6px;
        outline: none;
        cursor: pointer;
      " />
      <div class="mt-font-controls" style="justify-content: space-between; width: 100%; display: flex; gap: 8px;">
        <button id="mt-font-dec" class="mt-circle-btn" style="flex: 1; border-radius: 6px; height: 26px; font-size: 14px;">-</button>
        <button id="mt-font-inc" class="mt-circle-btn" style="flex: 1; border-radius: 6px; height: 26px; font-size: 14px;">+</button>
      </div>
    </div>
    
    <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px; display: flex; flex-direction: column; gap: 8px;">
      <div class="mt-label" style="font-size: 10px; opacity: 0.8; text-overflow: ellipsis; overflow: hidden; white-space: nowrap;">
        Target Size: <span id="mt-status-text" style="color: rgba(255,255,255,0.5);">No image</span>
      </div>
      <button id="mt-translate-btn" class="mt-action-btn">Translate</button>
      <button id="mt-clear-cache-btn" class="mt-action-btn" style="
        background: linear-gradient(135deg, #ef4444, #b91c1c);
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.35);
        margin-top: 4px;
      ">Clear Cache</button>
    </div>
  </div>
`;
document.body.appendChild(sidebar);

// Create & Inject Tooltip Container for hover details on translated text blocks
const tooltip = document.createElement("div");
tooltip.id = "manga-translator-tooltip";
tooltip.style.display = "none";
tooltip.style.position = "absolute";
tooltip.style.zIndex = "2147483647";
tooltip.style.pointerEvents = "none"; // so it doesn't block mouse movements
tooltip.innerHTML = `
  <div style="
    background: rgba(20, 20, 25, 0.95);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 8px;
    padding: 10px 14px;
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    color: #ffffff;
    box-shadow: 0 10px 25px rgba(0,0,0,0.4);
    max-width: 280px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  ">
    <div style="font-weight: 800; color: rgba(255, 255, 255, 0.5); text-transform: uppercase; font-size: 8px; letter-spacing: 0.8px;">Original Text</div>
    <div id="mt-tooltip-original" style="font-weight: 500; font-size: 12px; line-height: 1.3; color: #e4e4e7;"></div>
    <div style="font-weight: 800; color: rgba(255, 255, 255, 0.5); text-transform: uppercase; font-size: 8px; letter-spacing: 0.8px; margin-top: 4px;">Translation</div>
    <div id="mt-tooltip-trans" style="font-weight: 700; font-size: 13px; line-height: 1.3; color: #a5b4fc;"></div>
    <div style="border-top: 1px solid rgba(255,255,255,0.1); margin-top: 6px; padding-top: 5px; font-size: 10px; color: rgba(255,255,255,0.4); display: flex; justify-content: space-between; align-items: center;">
      <span>Rendered Font Size</span>
      <span id="mt-tooltip-size" style="font-weight: 800; color: #34d399;"></span>
    </div>
  </div>
`;
document.body.appendChild(tooltip);

// Create & Inject the tiny float Translate button for images
const imageTrigger = document.createElement("button");
imageTrigger.className = "mt-image-trigger";
imageTrigger.innerHTML = `🌐 Translate`;
document.body.appendChild(imageTrigger);

// UI DOM references
const sidebarToggle = document.getElementById("mt-sidebar-toggle");
const langJpBtn = document.getElementById("mt-lang-jp");
const langCnBtn = document.getElementById("mt-lang-cn");
const langEsBtn = document.getElementById("mt-lang-es");
const fontVal = document.getElementById("mt-font-val");
const fontSlider = document.getElementById("mt-font-slider");
const fontDecBtn = document.getElementById("mt-font-dec");
const fontIncBtn = document.getElementById("mt-font-inc");
const translateBtn = document.getElementById("mt-translate-btn");
const statusText = document.getElementById("mt-status-text");
const autoToggle = document.getElementById("mt-auto-toggle");
const autoStatusEl = document.getElementById("mt-auto-status");

// Sidebar Collapse / Expand Toggle
sidebarToggle.addEventListener("click", () => {
  sidebar.classList.toggle("collapsed");
  sidebarToggle.innerText = sidebar.classList.contains("collapsed") ? "🌐" : "→";
});

// UI Interactive Handlers
langJpBtn.addEventListener("click", () => {
  setLanguage("jp");
});

langCnBtn.addEventListener("click", () => {
  setLanguage("cn");
});

langEsBtn.addEventListener("click", () => {
  setLanguage("es");
});

fontSlider.addEventListener("input", (e) => {
  currentFontSize = parseInt(e.target.value);
  fontVal.innerText = currentFontSize;
  triggerInstantReRender();
});

fontDecBtn.addEventListener("click", () => {
  if (currentFontSize > 10) {
    currentFontSize--;
    fontVal.innerText = currentFontSize;
    fontSlider.value = currentFontSize;
    triggerInstantReRender();
  }
});

fontIncBtn.addEventListener("click", () => {
  if (currentFontSize < 48) {
    currentFontSize++;
    fontVal.innerText = currentFontSize;
    fontSlider.value = currentFontSize;
    triggerInstantReRender();
  }
});

function setLanguage(lang) {
  // Normalize aliases
  if (lang === "ja") lang = "jp";
  if (lang === "zh") lang = "cn";
  currentLanguage = lang;
  // Use classList.toggle(cls, force) to set each button cleanly
  langJpBtn.classList.toggle("active", lang === "jp");
  langCnBtn.classList.toggle("active", lang === "cn");
  langEsBtn.classList.toggle("active", lang === "es");
}

// Timeout handlers to prevent layout jitter on mouseout/mouseover
function startHideTimeout() {
  clearTimeout(hideTimeout);
  hideTimeout = setTimeout(() => {
    imageTrigger.classList.remove("visible");
  }, 1000);
}

imageTrigger.addEventListener("mouseenter", () => {
  clearTimeout(hideTimeout);
});

imageTrigger.addEventListener("mouseleave", () => {
  startHideTimeout();
});

// Target image hover scanner
document.addEventListener("mouseenter", (e) => {
  if (e.target && e.target.tagName === "IMG") {
    const img = e.target;
    // Cap minimum dimensions to prevent attaching onto small layout logos or page icons
    if (img.naturalWidth < 150 || img.naturalHeight < 150) return;

    // Ignore images that are off-screen (pre-fetched by the website for the next page)
    const rect = img.getBoundingClientRect();
    const isInViewport = rect.top < window.innerHeight && rect.bottom > 0
                      && rect.left < window.innerWidth  && rect.right > 0;
    if (!isInViewport) return;

    // Ignore already translated or loading images to avoid UI clutter
    const key = getImgKey(img);
    const state = imageStates.get(key);
    if (state && (state.isTranslated || state.isLoading)) return;

    clearTimeout(hideTimeout);
    activeTargetImage = img;

    // Position the trigger button in the top-right corner of the hovered image
    // (rect is already computed above for the viewport check)
    const top = rect.top + window.scrollY + 10;
    const left = rect.right + window.scrollX - 98;

    imageTrigger.style.top = `${top}px`;
    imageTrigger.style.left = `${left}px`;
    imageTrigger.classList.add("visible");

    // Sync sidebar active status and settings
    updateSidebarStatus(img);
  }
}, true);

document.addEventListener("mouseleave", (e) => {
  if (e.target && e.target.tagName === "IMG") {
    startHideTimeout();
  }
}, true);

function updateSidebarStatus(img) {
  if (!img) {
    statusText.innerText = "No image";
    return;
  }
  statusText.innerText = `${img.naturalWidth}x${img.naturalHeight}`;

  const state = imageStates.get(getImgKey(img));
  if (state && state.isLoading) {
    // Currently translating — show loading state, don't change language/font settings
    translateBtn.innerText = "Translating...";
  } else if (state) {
    setLanguage(state.language);
    currentFontSize = state.fontSize || 24;
    fontVal.innerText = currentFontSize;
    fontSlider.value = currentFontSize;
    translateBtn.innerText = state.isTranslated ? "Show Original" : "Show Translation";
  } else {
    translateBtn.innerText = "Translate";
  }
}

// Bounding box hover tooltips are now attached directly to individual text overlays.

// Image Extraction Helpers
function extractImageBase64(img) {
  return new Promise((resolve, reject) => {
    try {
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth || img.width;
      canvas.height = img.naturalHeight || img.height;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(img, 0, 0);
      const dataUrl = canvas.toDataURL("image/png");
      resolve(dataUrl);
    } catch (canvasErr) {
      console.warn("[MangaTranslator] Canvas export tainted. Falling back to background script fetch.", canvasErr);
      chrome.runtime.sendMessage({
        action: "fetch_image_as_base64",
        url: img.src
      }, (response) => {
        if (response && response.status === "success") {
          resolve(response.base64);
        } else {
          reject(new Error(response ? response.error : "Background worker fetch failed."));
        }
      });
    }
  });
}

// Perform Translation Pipeline Request
function performTranslation(img) {
  const key = getImgKey(img);
  const state = imageStates.get(key);

  // Guard: already loading — prevent duplicate requests from double-clicks
  if (state && state.isLoading) return;

  // Toggle existing translated visuals
  if (state) {
    if (state.isTranslated) {
      if (state.overlayElement) {
        state.overlayElement.style.display = "none";
      }
      state.isTranslated = false;
      translateBtn.innerText = "Show Translation";
      tooltip.style.display = "none";
    } else {
      if (state.overlayElement) {
        state.overlayElement.style.display = "block";
        repositionOverlay(img, state.overlayElement);
        drawCanvasMask(img, state.overlayElement, state.ocrResults);
        applyFontScaling(img, state.overlayElement, state.ocrResults, state.fontSize);
      }
      state.isTranslated = true;
      translateBtn.innerText = "Show Original";
    }
    return;
  }

  translateBtn.innerText = "Translating...";
  translateBtn.classList.add("loading");

  // Set loading state before firing request so any re-hover shows correct status
  imageStates.set(key, { isLoading: true, language: currentLanguage, fontSize: currentFontSize });

  extractImageBase64(img)
  .then(base64Data => {
    chrome.runtime.sendMessage({
      action: "translate_image",
      image: base64Data,
      language: currentLanguage,
      fontSize: currentFontSize
    }, (response) => {
      if (response && response.status === "success") {
        const newState = {
          isLoading: false,
          originalSrc: img.src,
          isTranslated: true,
          language: currentLanguage,
          fontSize: currentFontSize,
          ocrResults: response.ocrResults,
          overlayElement: null
        };

        const overlay = createTranslationOverlay(img, response.ocrResults, newState);
        newState.overlayElement = overlay;

        imageStates.set(key, newState);
        translateBtn.innerText = "Show Original";
      } else {
        imageStates.delete(key);
        alert("Translation failed: " + (response ? response.error : "Unknown error"));
        translateBtn.innerText = "Translate";
      }
      translateBtn.classList.remove("loading");
    });
  })
  .catch(err => {
    console.error("[MangaTranslator] Capture failed:", err);
    imageStates.delete(key);
    alert("Capture failed: " + err.message);
    translateBtn.innerText = "Translate";
    translateBtn.classList.remove("loading");
  });
}

// Real-time client-side font scale updates (0 VRAM / instant)
function triggerInstantReRender() {
  if (!activeTargetImage) return;
  const img = activeTargetImage;
  const state = imageStates.get(getImgKey(img));
  if (!state || !state.isTranslated || !state.overlayElement) return;

  state.fontSize = currentFontSize;
  applyFontScaling(img, state.overlayElement, state.ocrResults, currentFontSize);
}

// Action Button Listeners
imageTrigger.addEventListener("click", () => {
  if (!activeTargetImage) return;
  // Automatically open sidebar to show controls and state feedback
  sidebar.classList.remove("collapsed");
  sidebarToggle.innerText = "→";
  performTranslation(activeTargetImage);
});

translateBtn.addEventListener("click", () => {
  if (!activeTargetImage) return;
  performTranslation(activeTargetImage);
});

// Clear cache action button listener and overlay purging logic
const clearCacheBtn = document.getElementById("mt-clear-cache-btn");

function clearAllTranslations() {
  for (const [key, state] of imageStates.entries()) {
    if (state.overlayElement && state.overlayElement.parentNode) {
      state.overlayElement.parentNode.removeChild(state.overlayElement);
    }
    if (state.resizeObserver) {
      state.resizeObserver.disconnect();
    }
  }
  imageStates.clear();
  
  if (translateBtn) {
    translateBtn.innerText = "Translate";
    translateBtn.classList.remove("loading");
  }
  
  updateSidebarStatus(activeTargetImage);
}

clearCacheBtn.addEventListener("click", () => {
  if (clearCacheBtn.classList.contains("loading")) return;
  
  clearCacheBtn.innerText = "Clearing...";
  clearCacheBtn.classList.add("loading");
  
  chrome.runtime.sendMessage({ action: "clear_cache" }, (response) => {
    clearCacheBtn.classList.remove("loading");
    clearCacheBtn.innerText = "Clear Cache";
    
    if (response && response.status === "success") {
      clearAllTranslations();
      alert("Cache cleared and all overlays reset!");
    } else {
      alert("Failed to clear cache: " + (response ? response.error : "Unknown error"));
    }
  });
});

// --- Viewport-aware Auto-Translation Observers and Logic ---

function isValidMangaImage(img) {
  // Skip images not yet loaded
  if (!img.complete || !img.naturalWidth) return false;
  // Skip small icons, logos or page assets
  if (img.naturalWidth < 150 || img.naturalHeight < 150) return false;
  // Skip images that are already translated or currently loading
  const key = getImgKey(img);
  const state = imageStates.get(key);
  if (state) return false;
  return true;
}

function scheduleAutoTranslate(img) {
  if (!autoTranslateEnabled) return;
  if (!isValidMangaImage(img)) return;

  const key = getImgKey(img);

  // Clear any existing pending timer for this image
  if (autoTranslateTimers.has(key)) {
    clearTimeout(autoTranslateTimers.get(key));
  }

  // Wait 300ms of continuous visibility before translating
  // (prevents translating images that just scroll past quickly)
  const timer = setTimeout(() => {
    autoTranslateTimers.delete(key);
    // Re-check validity — user may have scrolled away or state may have changed
    if (!isValidMangaImage(img)) return;
    const rect = img.getBoundingClientRect();
    const stillVisible = rect.top < window.innerHeight && rect.bottom > 0
                      && rect.left < window.innerWidth  && rect.right > 0;
    if (!stillVisible) return;
    performTranslation(img);
  }, 300);

  autoTranslateTimers.set(key, timer);
}

function enableAutoTranslate() {
  // IntersectionObserver: fires when an img enters/leaves the real viewport
  pageIntersectionObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      const img = entry.target;
      const key = getImgKey(img);
      if (entry.isIntersecting) {
        scheduleAutoTranslate(img);
      } else {
        // Image scrolled away — cancel pending timer
        if (autoTranslateTimers.has(key)) {
          clearTimeout(autoTranslateTimers.get(key));
          autoTranslateTimers.delete(key);
        }
      }
    });
  }, {
    rootMargin: "0px",    // must be fully on screen — no pre-fetch margin
    threshold: 0.1        // at least 10% of the image must be visible
  });

  // Observe all current images on the page
  document.querySelectorAll("img").forEach(img => {
    observeIfValid(img);
  });

  // MutationObserver: watch for images added dynamically by frameworks (like React on MangaDex)
  domMutationObserver = new MutationObserver((mutations) => {
    mutations.forEach(mutation => {
      mutation.addedNodes.forEach(node => {
        if (node.nodeType !== 1) return; // element nodes only
        if (node.tagName === "IMG") {
          observeIfValid(node);
        }
        node.querySelectorAll?.("img").forEach(observeIfValid);
      });
    });
  });

  domMutationObserver.observe(document.body, {
    childList: true,
    subtree: true
  });

  autoStatusEl.innerText = "On — translating visible pages";
}

function observeIfValid(img) {
  // If image not yet loaded, wait for it then check size
  if (!img.complete) {
    img.addEventListener("load", () => {
      if (img.naturalWidth >= 150 && img.naturalHeight >= 150) {
        pageIntersectionObserver?.observe(img);
      }
    }, { once: true });
  } else if (img.naturalWidth >= 150 && img.naturalHeight >= 150) {
    pageIntersectionObserver?.observe(img);
  }
}

function disableAutoTranslate() {
  // Cancel all pending timers
  autoTranslateTimers.forEach(timer => clearTimeout(timer));
  autoTranslateTimers.clear();

  // Disconnect observers
  pageIntersectionObserver?.disconnect();
  pageIntersectionObserver = null;
  domMutationObserver?.disconnect();
  domMutationObserver = null;

  autoStatusEl.innerText = "Off — hover an image to translate manually";
}

// Attach Auto-Translate Toggle Listener
autoToggle.addEventListener("change", () => {
  autoTranslateEnabled = autoToggle.checked;
  
  // Save preference to storage (handle extension API or mock storage helper)
  if (chrome && chrome.storage && chrome.storage.local) {
    chrome.storage.local.set({ autoTranslateEnabled });
  } else {
    localStorage.setItem("mock_storage_autoTranslateEnabled", autoTranslateEnabled);
  }

  if (autoTranslateEnabled) {
    enableAutoTranslate();
  } else {
    disableAutoTranslate();
  }
});

// Load auto-translate preference on startup
if (chrome && chrome.storage && chrome.storage.local) {
  chrome.storage.local.get(["autoTranslateEnabled"], (result) => {
    if (result && result.autoTranslateEnabled) {
      autoTranslateEnabled = true;
      autoToggle.checked = true;
      enableAutoTranslate();
    }
  });
} else {
  const saved = localStorage.getItem("mock_storage_autoTranslateEnabled");
  if (saved === "true") {
    autoTranslateEnabled = true;
    autoToggle.checked = true;
    enableAutoTranslate();
  }
}

})();
