# DriftGuard AWS

Single-repo bundle with the Python/boto3 CLI scanner in `backend/` and a Vercel-ready static dashboard in `public/`.

## Single-Flow GitHub + Vercel Deploy
1. Extract `driftguard-aws-vercel-ready.zip` and push all files to `main`.
2. Import into Vercel with **default settings** (Root Directory `.`).
   - `package.json` gives Vercel a Node/static build signal so Python auto-detection is bypassed.
   - `public/` holds `index.html`, `app.js`, and `sample-drift-report.json`.
   - `.vercelignore` excludes `backend/` and `demo-data/` from deployment uploads.

## CLI Scanner
```bash
pip install -r backend/requirements.txt
python backend/driftguard.py --state state.json --region ap-south-1 --out drift-report.json
```
