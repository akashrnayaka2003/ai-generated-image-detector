# AI-Generated Image Detector — Web App

Full-stack demo: a plain HTML/CSS/JS frontend and a Python Flask backend that
calls a **compiled MATLAB** detector (`detect.exe`, MATLAB Runtime) and shows
the verdict, confidence, and per-pipeline breakdown.

```
webapp/
├── app.py                 Flask backend (serves UI + /predict)
├── requirements.txt
├── templates/
│   └── index.html         single-page UI
├── static/
│   ├── style.css          styling (no CSS libraries)
│   └── script.js          drag-drop + fetch + rendering (no JS frameworks)
├── uploads/               temp images (auto-created, auto-cleaned)
└── matlab_model/
    ├── detect.m           MATLAB entry-point source (compile this)
    └── detect.exe         ← put the compiled executable here
```

## 1. Build the MATLAB detector (`detect.exe`)

In the MATLAB Command Window, first change to the **project root** (where
`fn_*.m` and `models/` live), then run `mcc` **on a single line**:

```matlab
cd 'C:\Users\akash\OneDrive\Desktop\Project_claude'
mcc -m webapp/matlab_model/detect.m -a fn_predictSingle.m -a fn_readImage.m -a fn_extractFeatures.m -a fn_standardize.m -a models -d webapp/matlab_model
```

Notes:
- Do NOT use `^` to split the command — that is a Windows CMD continuation and
  fails inside MATLAB. Keep `mcc ...` on one line (or use `...` to continue).
- Run it from the project root, otherwise relative paths like
  `webapp/matlab_model` resolve against the wrong folder.

- `-a models` bundles the three `.mat` models into the executable.
- `detect.m` auto-locates the models at run time (bundled, env var
  `DETECT_MODELS_DIR`, or a `models/` folder); no edits needed.
- Requires **MATLAB Compiler**. End users only need the free
  **MATLAB Runtime (MCR)** matching R2025b — not a MATLAB license.

Quick sanity check from a terminal:

```
detect.exe path\to\image.jpg
{"label":"AI-Generated","confidence":91.4,"resnet":"AI-Generated","handcrafted":"AI-Generated","hybrid":"Real"}
```

## 2. Run the web app

```bash
cd webapp
python -m pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in a browser. To test from a phone on the same
Wi-Fi, use `http://<your-PC-IP>:5000` (the server binds to 0.0.0.0).

### Demo before compiling the model (mock mode)

To try the full upload -> result flow before `detect.exe` exists, run with
`MOCK_DETECT` enabled. The backend then returns a believable, image-specific
fake result and the UI shows a "Demo mode" notice.

```powershell
# Windows PowerShell
$env:MOCK_DETECT = "1"; python app.py
```
```bash
# macOS / Linux
MOCK_DETECT=1 python app.py
```

Confirm with `GET /health` -> `{"mock_mode": true, ...}`. Unset the variable
(or just don't set it) to return to live mode that calls `detect.exe`.

## Notes

- `/health` returns `{"status":"ok","model_present":true/false}` — handy to
  confirm the exe is found.
- Uploads are capped at 16 MB and limited to common image types.
- The backend tolerates extra warning lines from the MATLAB Runtime; it scans
  stdout for the JSON result line.
