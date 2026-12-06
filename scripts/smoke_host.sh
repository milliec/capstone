#!/usr/bin/env bash
# Black-box check of a running copy of the app, from outside, over HTTP. Works on your laptop and on the host.
# Usage:  scripts/smoke_host.sh http://127.0.0.1:8000
#         scripts/smoke_host.sh https://<your-service>.onrender.com
# It only READS pages and signs in as the mock specialist. It sends no key and no secret, starts no review,
# and prints no cookie. Exit code 0 = every check passed.
set -uo pipefail

base="${1:-}"
if [ -z "$base" ]; then echo "Usage: scripts/smoke_host.sh <base-url>"; exit 2; fi
base="${base%/}"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
jar="$work/cookies"
fail=0
pass() { echo "PASS  $1"; }
miss() { echo "FAIL  $1"; fail=1; }
# expect "<what>" <command...>: passes when the command succeeds
expect() { local what="$1"; shift; if "$@" >/dev/null 2>&1; then pass "$what"; else miss "$what"; fi; }
# expect_not "<what>" <command...>: passes when the command fails (the thing is NOT there)
expect_not() { local what="$1"; shift; if "$@" >/dev/null 2>&1; then miss "$what"; else pass "$what"; fi; }

# A cold free host can take about a minute to wake up, so wait for /health.
for i in $(seq 1 24); do
  curl -fsS --max-time 10 "$base/health" 2>/dev/null | grep -q '"ok"' && break
  if [ "$i" = 24 ]; then miss "/health did not answer within about 2 minutes"; exit 1; fi
  sleep 5
done
pass "/health answers ok"

curl -sS -D "$work/headers" -o /dev/null --max-time 20 "$base/sign-in"
for h in content-security-policy x-content-type-options x-frame-options referrer-policy \
         permissions-policy strict-transport-security; do
  expect "header on /sign-in: $h" grep -qi "^$h:" "$work/headers"
done
expect "policy forbids scripts (script-src 'none')" grep -qi "script-src 'none'" "$work/headers"
expect "no page may frame this site (X-Frame-Options: DENY)" grep -qi "^x-frame-options: DENY" "$work/headers"

# Signed out: /openapi.json must look like any page that does not exist (a redirect to sign-in), no route list.
code="$(curl -sS -o "$work/openapi_out" -w '%{http_code}' --max-time 20 "$base/openapi.json")"
location="$(curl -sS -o /dev/null -D - --max-time 20 "$base/openapi.json" | grep -i '^location:' | tr -d '\r')"
expect "signed-out /openapi.json answers 303 (got $code)" test "$code" = 303
expect "signed-out /openapi.json redirects to /sign-in" grep -qi "/sign-in" <<<"$location"
expect_not "signed-out /openapi.json lists no routes" grep -q '"paths"' "$work/openapi_out"

# Signed in as the mock specialist: the page that starts a review must say stand-in, never real model.
curl -sS -D "$work/signin_headers" -o /dev/null -c "$jar" --max-time 20 -d "identity_id=specialist-1" "$base/sign-in"
case "$base" in
  https://*) expect "Secure flag on the session cookie (https host)" grep -qi "^set-cookie:.*; secure" "$work/signin_headers" ;;
  *) echo "SKIP  Secure flag check (plain http: the flag is off on purpose for local runs)" ;;
esac
curl -sS -b "$jar" -o "$work/runs_page" --max-time 30 "$base/specialist/runs"
expect "specialist page says: stand-in agents (no AI model is called)" grep -q "stand-in agents" "$work/runs_page"
expect_not "specialist page never says: real model" grep -qi "real model" "$work/runs_page"
curl -sS -b "$jar" -o "$work/openapi_in" --max-time 20 "$base/openapi.json"
expect "signed-in /openapi.json is served (the signed-in-only rule)" grep -q '"paths"' "$work/openapi_in"

echo
if [ "$fail" = 0 ]; then echo "SMOKE: all checks passed on $base"; else echo "SMOKE: FAILED on $base"; fi
exit "$fail"
