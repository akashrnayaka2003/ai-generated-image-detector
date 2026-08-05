# =========================================================================
# app.py  —  Flask backend for AI-Generated Image Detection
# -------------------------------------------------------------------------
# Responsibilities:
#   GET  /            -> serve the single-page frontend (templates/index.html)
#   POST /predict     -> receive an uploaded image, run it through the
#                        compiled MATLAB detector (matlab_model/detect.exe),
#                        parse the JSON it prints to stdout, and return it.
#
# MATLAB subprocess contract:
#   detect.exe <image_path>
#   -> prints ONE line of JSON to stdout, e.g.
#   {"label":"AI-Generated","confidence":91.4,
#    "resnet":"AI-Generated","handcrafted":"AI-Generated","hybrid":"Real"}
#
# No JS frameworks / CSS libraries are used anywhere in this project.
# =========================================================================

import os
import json
import uuid
import hashlib
import random
import subprocess
from flask import Flask, request, jsonify, render_template

# --- paths (all resolved relative to this file, so CWD does not matter) ---
APP_ROOT   = os.path.dirname(os.path.abspath(__file__))
MODEL_EXE  = os.path.join(APP_ROOT, "matlab_model", "detect.exe")
UPLOAD_DIR = os.path.join(APP_ROOT, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- configuration --------------------------------------------------------
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "webp", "tif", "tiff"}
MAX_CONTENT_BYTES  = 16 * 1024 * 1024     # reject uploads larger than 16 MB
MODEL_TIMEOUT_SEC  = 120                  # MCR can be slow on first launch

# Mock mode: when enabled, the backend fabricates a believable result instead
# of calling detect.exe. This lets the full upload->result flow be demoed
# before the MATLAB executable is compiled. Enable by setting the environment
# variable MOCK_DETECT=1 before launching (see README).
USE_MOCK = os.environ.get("MOCK_DETECT", "").strip().lower() in \
           ("1", "true", "yes", "on")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_BYTES


# -------------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------------
def file_ext(filename):
    """Lower-cased extension without the dot (e.g. 'jpg'); '' if none."""
    if "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()


def allowed_file(filename):
    """Return True if the filename has a permitted image extension."""
    return file_ext(filename) in ALLOWED_EXTENSIONS


def extract_json_line(stdout_text):
    """
    The MCR runtime sometimes prints warnings before the result. Scan every
    line of stdout and return the first one that parses as JSON containing a
    'label' field. Returns a dict, or None if no valid result line is found.
    """
    for line in stdout_text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "label" in obj:
            return obj
    return None


def mock_result(image_path):
    """
    Produce a believable fake result for demos (MOCK_DETECT=1). The output is
    DETERMINISTIC per image (seeded by a hash of the file bytes), so the same
    image always yields the same verdict while different images vary. The
    Hybrid model is the final verdict; the other two pipelines agree with it
    most of the time, with occasional disagreement to look realistic.
    """
    with open(image_path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    rng = random.Random(int(digest, 16))   # reproducible per-image randomness

    def label_for(p):
        return "AI-Generated" if p >= 0.5 else "Real"

    p_ai   = rng.uniform(0.05, 0.95)                       # hybrid probability
    jitter = lambda spread: min(0.99, max(0.01, p_ai + rng.uniform(-spread, spread)))
    hybrid      = label_for(p_ai)
    resnet      = label_for(jitter(0.15))
    handcrafted = label_for(jitter(0.30))                  # noisiest pipeline

    confidence = 100.0 * (p_ai if p_ai >= 0.5 else 1.0 - p_ai)
    return {
        "label":       hybrid,
        "confidence":  round(confidence, 1),
        "resnet":      resnet,
        "handcrafted": handcrafted,
        "hybrid":      hybrid,
        "mock":        True,        # flag so the UI/clients know it's not real
    }


def run_model(image_path):
    """
    Invoke the compiled MATLAB executable on the saved image and return the
    parsed result dict. Raises RuntimeError with a human-readable message on
    any failure so the caller can turn it into a clean HTTP error.
    """
    # demo shortcut: skip the exe entirely and return a fabricated result
    if USE_MOCK:
        return mock_result(image_path)

    if not os.path.isfile(MODEL_EXE):
        raise RuntimeError(
            "Model executable not found at %s. Build/copy detect.exe first."
            % MODEL_EXE)

    try:
        # capture_output=True grabs stdout+stderr; text=True decodes to str
        completed = subprocess.run(
            [MODEL_EXE, image_path],
            capture_output=True,
            text=True,
            timeout=MODEL_TIMEOUT_SEC,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("Model timed out after %d s." % MODEL_TIMEOUT_SEC)
    except OSError as exc:
        raise RuntimeError("Failed to launch model: %s" % exc)

    # A non-zero exit code usually means the MATLAB function errored out.
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()
        raise RuntimeError("Model exited with code %d. %s"
                           % (completed.returncode, detail[:400]))

    result = extract_json_line(completed.stdout)
    if result is None:
        # Surface whatever the exe printed to aid debugging.
        snippet = (completed.stdout or completed.stderr or "").strip()[:400]
        raise RuntimeError("No valid JSON result from model. Output: %s"
                           % snippet)
    return result


# -------------------------------------------------------------------------
# Routes
# -------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    """Serve the single-page UI."""
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    """
    Accept a multipart image upload (field name 'image'), run the detector,
    and return its JSON result. On any problem, return {'error': ...} with an
    appropriate HTTP status so the frontend can show a message.
    """
    # 1) validate that a file was actually sent
    if "image" not in request.files:
        return jsonify(error="No image field in the request."), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify(error="No file selected."), 400
    if not allowed_file(file.filename):
        return jsonify(error="Unsupported file type. Use PNG/JPG/etc."), 400

    # 2) save to a uniquely named temp file (avoids collisions between users)
    ext       = file_ext(file.filename)
    temp_name = "%s.%s" % (uuid.uuid4().hex, ext)
    temp_path = os.path.join(UPLOAD_DIR, temp_name)
    file.save(temp_path)

    # 3) run the model and always clean up the temp file afterwards
    try:
        result = run_model(temp_path)
    except RuntimeError as exc:
        return jsonify(error=str(exc)), 502
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass  # best-effort cleanup; ignore if already gone

    # 4) normalize/forward the result to the browser
    return jsonify(result), 200


@app.route("/health", methods=["GET"])
def health():
    """Lightweight check that the server is up and the model exe exists."""
    return jsonify(status="ok",
                   model_present=os.path.isfile(MODEL_EXE),
                   mock_mode=USE_MOCK)


# -------------------------------------------------------------------------
# Entry point
# -------------------------------------------------------------------------
if __name__ == "__main__":
    # make the mode obvious in the console at startup
    if USE_MOCK:
        print(" * MOCK_DETECT is ON — returning fabricated results (no exe).")
    else:
        print(" * Live mode — calling %s" % MODEL_EXE)
    # host=0.0.0.0 lets you open it from a phone on the same Wi-Fi network
    app.run(host="0.0.0.0", port=5000, debug=True)
