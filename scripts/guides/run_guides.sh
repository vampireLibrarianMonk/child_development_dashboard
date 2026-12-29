#!/usr/bin/env bash
# run_guides.sh: check the user guides against a running site, and record the results.
#
#   scripts/guides/run_guides.sh local        # throwaway local server, temp database (default)
#   scripts/guides/run_guides.sh prod         # the live site, using the faux profile only
#
# Both modes: create the faux profile "Avery Sample", run app/frontend/tests/guides.spec.js (a screenshot and
# a pass/fail line per guide step), remove the faux profile, and print where the results are.
#
# Prod mode needs the admin credential: it reads it from Secrets Manager into memory only (never printed),
# so run it from a shell with AWS access. It touches only the profile named "Avery Sample", which it
# creates and deletes; it refuses to start if that name already exists. It never sends email.
set -euo pipefail
cd "$(dirname "$0")/../.."
MODE="${1:-local}"
PY=".venv-test/bin/python"
umask 077
OUT="$(mktemp -d)/guide-run"; mkdir -p "$OUT"
SERVER_PID=""
cleanup() { [ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null || true; }
trap cleanup EXIT

if [ "$MODE" = "local" ]; then
  (cd app/frontend && npm run build --silent)
  PORT="$($PY -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')"
  BASE="http://127.0.0.1:$PORT"
  # A clean environment: no AWS settings, so nothing can reach production storage or the write fence.
  (cd app/backend && env -i HOME="$HOME" PATH="$PATH" DEPLOY_MODE=local WRITE_FENCE=0 \
     SECRET_KEY="guide-run-only-secret-guide-run-only-secret" DATABASE_URL="sqlite:///$OUT/guide.db" \
     ../../$PY -m uvicorn main:app --host 127.0.0.1 --port "$PORT" --no-access-log >"$OUT/server.log" 2>&1) &
  for _ in $(seq 1 60); do curl -fs "$BASE/api/alive" >/dev/null 2>&1 && break; sleep 0.5; done
  curl -fs "$BASE/api/alive" >/dev/null || { echo "local server didn't start:" >&2; tail -5 "$OUT/server.log" >&2; exit 1; }
  # The server's own pid (from its port), so cleanup stops exactly that process.
  SERVER_PID="$(ss -ltnp 2>/dev/null | grep ":$PORT " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2)"
  export LP_ADMIN_USER=admin LP_ADMIN_PASS=changeme
elif [ "$MODE" = "prod" ]; then
  set -a; . ./.arn-env; set +a
  BASE="https://life-planning.my-deployment.com"
  SECRET="$(timeout 30 aws secretsmanager get-secret-value --secret-id "$ADMIN_SECRET_ARN" --region us-east-1 --query SecretString --output text)"
  LP_ADMIN_USER="$($PY -c 'import json,sys;print(json.loads(sys.argv[1]).get("username","admin"))' "$SECRET")"
  LP_ADMIN_PASS="$($PY -c 'import json,sys;print(json.loads(sys.argv[1])["password"])' "$SECRET")"
  unset SECRET; export LP_ADMIN_USER LP_ADMIN_PASS
  # Don't let the app tooling see production settings beyond what it needs.
  unset DB_REPLICA_BUCKET WRITER_RECORD_BUCKET LITESTREAM_REPLICA_PATH
  # Screens that show other people (the Profiles list, Manage users) are checked but not photographed.
  export LP_GUIDE_PRIVATE=1
else
  echo "usage: $0 [local|prod]" >&2; exit 2
fi

$PY scripts/guides/faux_profile.py setup --base-url "$BASE" --admin-user "$LP_ADMIN_USER" >"$OUT/profile_id"
set +e
(cd app/frontend && LP_BASE_URL="$BASE" LP_GUIDE_OUT="$OUT" npx playwright test tests/guides.spec.js \
   --project=desktop --reporter=line --trace=off) >"$OUT/playwright.log" 2>&1
RC=$?
set -e
$PY scripts/guides/faux_profile.py teardown --base-url "$BASE" --admin-user "$LP_ADMIN_USER" >"$OUT/teardown.log" 2>&1 || {
  echo "WARNING: teardown failed; remove the \"Avery Sample\" profile by hand" >&2; cat "$OUT/teardown.log" >&2; }
unset LP_ADMIN_PASS

$PY - "$OUT/results.jsonl" <<'PY'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])] if __import__("os").path.exists(sys.argv[1]) else []
print(f"guide steps: {len(rows)}  passed: {sum(r['ok'] for r in rows)}  failed: {sum(not r['ok'] for r in rows)}")
for r in rows:
    if not r["ok"]:
        print(f"  FAILED {r['guide']} / {r['step']}: {r['note'][:160]}")
PY
echo "results and screenshots: $OUT"
exit $RC
