#!/usr/bin/env bash
# [Shared] Serve Debug Gym v2 from this computer to the internet through ngrok.
#
#   ./serve_ngrok.sh               # start; prints the public https address
#   ./serve_ngrok.sh --demo-cards  # also show the one-click demo sign-in cards (anyone can use them)
#   NGROK_DOMAIN=name.ngrok-free.app ./serve_ngrok.sh   # use your fixed ngrok domain
#
# Press Ctrl+C to stop both the website and the tunnel.
# Needs: ngrok with an authtoken (`ngrok config add-authtoken <token>`), Python environment.
# Browser VS Code only opens on this computer; other people get the website only.
set -euo pipefail

PORT="${PORT:-8000}"
DEMO_LOGIN=0
[[ "${1:-}" == "--demo-cards" ]] && DEMO_LOGIN=1

cd "$(dirname "$0")"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/debug-gym"
mkdir -p "$STATE"

if [[ -x .venv/bin/python ]]; then PYTHON=.venv/bin/python
elif [[ -x ../venv/bin/python ]]; then PYTHON=../venv/bin/python
else echo "No Python environment. Run: python3 run.py --no-browser (once), then try again." >&2; exit 1
fi
command -v ngrok >/dev/null || { echo "ngrok is not installed." >&2; exit 1; }
if ss -ltn "sport = :$PORT" | grep -q LISTEN; then
  echo "Port $PORT is already in use. Stop that program or run: PORT=8001 $0" >&2; exit 1
fi

# A fixed secret key kept outside the project, so people stay signed in across restarts.
KEY_FILE="$STATE/secret_key"
if [[ ! -s "$KEY_FILE" ]]; then
  (umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(50))' > "$KEY_FILE")
fi

cleanup() {
  trap - EXIT INT TERM
  echo; echo "Stopping..."
  kill "${NGROK_PID:-}" "${SERVER_PID:-}" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

# 1. Open the tunnel first, so the website knows its public address when it starts.
NGROK_ARGS=(http "$PORT" --log "$STATE/ngrok.log")
[[ -n "${NGROK_DOMAIN:-}" ]] && NGROK_ARGS+=(--url "https://$NGROK_DOMAIN")
ngrok "${NGROK_ARGS[@]}" >/dev/null &
NGROK_PID=$!

PUBLIC_URL=""
for _ in $(seq 30); do
  PUBLIC_URL=$(curl -s http://127.0.0.1:4040/api/tunnels 2>/dev/null | python3 -c '
import json, sys
try:
    print(next(t["public_url"] for t in json.load(sys.stdin)["tunnels"] if t["public_url"].startswith("https")))
except Exception:
    pass' || true)
  [[ -n "$PUBLIC_URL" ]] && break
  kill -0 "$NGROK_PID" 2>/dev/null || { echo "ngrok stopped. See $STATE/ngrok.log" >&2; exit 1; }
  sleep 1
done
[[ -n "$PUBLIC_URL" ]] || { echo "ngrok gave no address. See $STATE/ngrok.log" >&2; exit 1; }
PUBLIC_HOST="${PUBLIC_URL#https://}"

# 2. Start the website. It listens on every address so the VS Code containers can submit
#    through Docker's bridge (172.17.0.1); ALLOWED_HOSTS still refuses any other address.
export DJANGO_DEBUG=0
export DJANGO_SECRET_KEY="$(cat "$KEY_FILE")"
export DJANGO_ALLOWED_HOSTS="$PUBLIC_HOST,localhost,127.0.0.1,172.17.0.1,host.docker.internal"
export DJANGO_CSRF_TRUSTED_ORIGINS="$PUBLIC_URL"
export DJANGO_DEMO_LOGIN="$DEMO_LOGIN"
export DEBUG_GYM_SITE_URL="$PUBLIC_URL"
export DEBUG_GYM_IDE_SERVER_URL="http://172.17.0.1:$PORT"

"$PYTHON" manage.py migrate --no-input -v0
"$PYTHON" manage.py runserver --insecure --noreload "0.0.0.0:$PORT" >> "$STATE/server.log" 2>&1 &
SERVER_PID=$!

for _ in $(seq 30); do
  curl -s -o /dev/null "http://127.0.0.1:$PORT/accounts/login/" && break
  kill -0 "$SERVER_PID" 2>/dev/null || { echo "The website stopped. See $STATE/server.log" >&2; exit 1; }
  sleep 1
done

echo
echo "  Debug Gym is live:  $PUBLIC_URL"
echo "  On this computer:   http://localhost:$PORT"
[[ "$DEMO_LOGIN" == 1 ]] && echo "  Demo sign-in cards are ON: anyone with the address can use them."
echo "  Logs: $STATE/server.log and $STATE/ngrok.log"
echo "  Keep this window open and the computer awake. Ctrl+C stops everything."
echo
wait "$SERVER_PID"
