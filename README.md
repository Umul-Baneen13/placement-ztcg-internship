# placement-ztcg-internship

An isolated cloud security and DevSecOps learning lab. It includes repository hygiene, secret scanning, a vulnerability disclosure policy, and a deterministic synthetic auth/API event generator. All identities, IP addresses, and events are fictional (documentation IP ranges are used).

## Quick start

```powershell
git init -b main
python --version  # Python 3.10+
python scripts/generate_siem_logs.py --count 100 --seed 2026 --output work/auth-api.jsonl
```

The output file is ignored by Git. Omit `--output` to print JSON Lines to standard output. Repeating the same command produces identical content. Use `--start 2026-01-01T00:00:00Z` to select a different fixed UTC start time.

## Secret scanning

Install Gitleaks using its official installation guide, then scan the repository before committing:

```powershell
gitleaks dir --redact --config .gitleaks.toml
```

Install the local pre-push hook (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install-gitleaks-hook.ps1
```

The hook scans the Git changes before each push and blocks the push if a finding is detected. Hooks are local controls; configure a required Gitleaks CI check in GitHub branch protection to enforce the same policy for every contributor. Never put actual secrets in test fixtures. `.env.example` may contain names and blank values only.

## GitHub setup and branch protection

Create a **public** repository named `placement-ztcg-internship` only if public visibility is appropriate for your course; do not publish credentials or private data. Push `main`, then enable branch protection (Settings → Branches / Rulesets):

- Require a pull request before merging, with at least one approval where available.
- Require the Gitleaks secret scan status check to pass.
- Require conversation resolution and up-to-date branches.
- Block force pushes and deletion of the protected branch.
- Require signed commits if signing is configured for the cohort.

## Event schema

Each JSONL record contains an ISO-8601 UTC `timestamp`, stable `event_id`, `event_type`, fictional `user_id`, documentation-range `source_ip`, outcome, and event-specific context. Events cover ordinary successful logins/API requests, invalid-password or MFA-denied logins, and denied cross-owner API probes (`403`). The seed controls all random choices; timestamps advance in fixed seven-second intervals.

## Repository files

- `.gitignore` excludes environment files, private-key formats, local logs, and generated JSONL.
- `.gitleaks.toml` extends Gitleaks defaults and adds bearer-token and private-key checks.
- `SECURITY.md` defines scope, private reporting, response targets, and coordinated disclosure.
- `scripts/generate_siem_logs.py` emits reproducible fictional telemetry.
