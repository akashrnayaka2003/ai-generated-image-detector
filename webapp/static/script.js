/* =========================================================================
   script.js  —  Frontend logic (vanilla JS, no frameworks)
   - drag & drop / click to choose an image
   - preview the image
   - POST it to /predict and render the verdict, confidence, and pipelines
   ========================================================================= */

// ----- grab DOM elements once -----
const dropZone    = document.getElementById("dropZone");
const fileInput   = document.getElementById("fileInput");
const previewWrap = document.getElementById("previewWrap");
const previewImg  = document.getElementById("previewImg");
const resetBtn    = document.getElementById("resetBtn");
const loader      = document.getElementById("loader");
const errorBox    = document.getElementById("errorBox");
const resultBox   = document.getElementById("result");

const verdictBadge = document.getElementById("verdictBadge");
const mockNote     = document.getElementById("mockNote");
const confValue    = document.getElementById("confValue");
const confBar      = document.getElementById("confBar");
const resnetCell      = document.getElementById("resnetCell");
const handcraftedCell = document.getElementById("handcraftedCell");
const hybridCell      = document.getElementById("hybridCell");

// allowed image types (mirrors the backend whitelist)
const ALLOWED = ["image/png", "image/jpeg", "image/bmp", "image/webp",
                 "image/gif", "image/tiff"];

// ----- small helpers to toggle visibility -----
function show(el) { el.classList.remove("hidden"); }
function hide(el) { el.classList.add("hidden"); }

/* Treat a label as "AI" if it contains "ai" (covers "AI-Generated"); else
   it is considered Real. Centralised so badge/pill/bar stay consistent. */
function isAI(label) {
  return String(label).toLowerCase().includes("ai");
}

// =========================================================================
// Drag & drop wiring
// =========================================================================

// Clicking (or pressing Enter/Space on) the zone opens the file dialog.
dropZone.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); }
});

// Prevent the browser from opening the file when dropped anywhere.
["dragenter", "dragover", "dragleave", "drop"].forEach((evt) => {
  dropZone.addEventListener(evt, (e) => { e.preventDefault(); e.stopPropagation(); });
});

// Visual highlight while dragging over the zone.
["dragenter", "dragover"].forEach((evt) =>
  dropZone.addEventListener(evt, () => dropZone.classList.add("dragover")));
["dragleave", "drop"].forEach((evt) =>
  dropZone.addEventListener(evt, () => dropZone.classList.remove("dragover")));

// Handle a dropped file.
dropZone.addEventListener("drop", (e) => {
  const files = e.dataTransfer.files;
  if (files && files.length > 0) handleFile(files[0]);
});

// Handle a file chosen via the dialog.
fileInput.addEventListener("change", () => {
  if (fileInput.files.length > 0) handleFile(fileInput.files[0]);
});

// "Choose another image" resets the UI back to the empty state.
resetBtn.addEventListener("click", resetUI);

// =========================================================================
// Core flow
// =========================================================================

function handleFile(file) {
  // clear any previous result/error
  hide(resultBox);
  hide(errorBox);

  // basic client-side validation (server validates again)
  if (!file.type.startsWith("image/") ||
      (ALLOWED.length && !ALLOWED.includes(file.type) && file.type !== "")) {
    return showError("Please choose a valid image file (PNG, JPG, etc.).");
  }

  // show a local preview using an object URL
  previewImg.src = URL.createObjectURL(file);
  hide(dropZone);
  show(previewWrap);

  // send to the backend
  uploadAndPredict(file);
}

function uploadAndPredict(file) {
  // build multipart form data with field name 'image' (matches Flask)
  const formData = new FormData();
  formData.append("image", file);

  show(loader);          // spinner on
  hide(resultBox);
  hide(errorBox);

  fetch("/predict", { method: "POST", body: formData })
    .then(async (response) => {
      // parse JSON regardless of status so we can read error messages
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.error || ("Server error (" + response.status + ")"));
      }
      return data;
    })
    .then((data) => {
      hide(loader);
      renderResult(data);
    })
    .catch((err) => {
      hide(loader);
      showError(err.message || "Something went wrong. Please try again.");
    });
}

// =========================================================================
// Rendering
// =========================================================================

function renderResult(data) {
  // --- verdict badge ---
  const aiVerdict = isAI(data.label);
  verdictBadge.textContent = data.label || "Unknown";
  verdictBadge.classList.remove("badge-real", "badge-ai");
  verdictBadge.classList.add(aiVerdict ? "badge-ai" : "badge-real");

  // show the demo-mode notice only when the backend flags a mock result
  if (data.mock) { show(mockNote); } else { hide(mockNote); }

  // --- confidence bar ---
  // clamp confidence to 0..100 and guard against missing/NaN values
  let conf = Number(data.confidence);
  if (!isFinite(conf)) conf = 0;
  conf = Math.max(0, Math.min(100, conf));
  confValue.textContent = conf.toFixed(1) + "%";
  confBar.classList.remove("fill-real", "fill-ai");
  confBar.classList.add(aiVerdict ? "fill-ai" : "fill-real");
  // set width on next frame so the CSS transition animates from 0
  requestAnimationFrame(() => { confBar.style.width = conf + "%"; });

  // --- per-pipeline pills ---
  setPill(resnetCell,      data.resnet);
  setPill(handcraftedCell, data.handcrafted);
  setPill(hybridCell,      data.hybrid);

  show(resultBox);
}

// Fill one pipeline cell with its label and the matching colour pill.
function setPill(cell, label) {
  const text = label || "—";
  cell.textContent = text;
  cell.classList.remove("pill-real", "pill-ai");
  if (label) cell.classList.add(isAI(label) ? "pill-ai" : "pill-real");
}

// =========================================================================
// Error + reset
// =========================================================================

function showError(message) {
  errorBox.textContent = message;
  show(errorBox);
}

function resetUI() {
  fileInput.value = "";          // allow re-selecting the same file
  previewImg.removeAttribute("src");
  hide(previewWrap);
  hide(resultBox);
  hide(errorBox);
  hide(loader);
  confBar.style.width = "0%";
  show(dropZone);
}
