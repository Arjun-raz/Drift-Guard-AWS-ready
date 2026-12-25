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

DriftGuard AWS is a cloud infrastructure drift and security-exposure checker: it compares a desired Terraform/state snapshot against live AWS EC2 resources and security groups, flags mismatches or risky rules, and renders the report in a static web dashboard.

What It Actually Does
CLI scanner (backend/driftguard.py): Loads a desired-state JSON file, queries AWS EC2 (describe_instances and describe_security_groups) using boto3 for a given region, and produces a drift report JSON.

Drift & policy checks:
Flags instances present in desired state that are missing in AWS (MISSING_IN_AWS, HIGH).
Flags instance_type mismatches between desired state and AWS (ATTRIBUTE_DRIFT, MEDIUM).
Flags 0.0.0.0/0 ingress rules on security groups (OPEN_INGRESS_RULE, CRITICAL for ports 22/3389, HIGH otherwise).

Dashboard (public/):
Displays summary KPIs (findings_count, critical, high, medium), loads ./sample-drift-report.json by default, and lets you upload any report JSON in the browser without running a backend server.

Its Job / Purpose:

Catch "silent" infra changes: Spot manual console edits, deleted instances, or drifted instance types before they cause outages or surprise bills.
Surface basic network exposure: Highlight public ingress rules quickly during reviews or demos.
Shareable reporting: Turn CLI output into a readable visual artifact you can inspect or hand off without exposing AWS credentials to the web app.

