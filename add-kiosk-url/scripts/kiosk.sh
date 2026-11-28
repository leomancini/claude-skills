#!/usr/bin/env bash
# Helper for the FCC kiosk URL rotation (https://kiosk.fcc.lol/config).
# The API key is read from a local file and is never stored in this repo.
#
# Usage:
#   kiosk.sh list [screen]                      # list all URLs (incl. disabled)
#   kiosk.sh add <id> <title> <url> [screen]    # add a URL to the rotation
#   kiosk.sh remove <id> [screen]               # remove a URL
#   kiosk.sh show <id> [screen]                 # switch the kiosk to a URL now
#
# screen defaults to "A".
set -euo pipefail

SERVER="https://kiosk-server.fcc.lol"
KEY_FILE="${FCC_KIOSK_API_KEY_FILE:-$HOME/.config/fcc-kiosk/api-key}"

if [[ -n "${FCC_KIOSK_API_KEY:-}" ]]; then
  KEY="$FCC_KIOSK_API_KEY"
elif [[ -r "$KEY_FILE" ]]; then
  KEY="$(tr -d '[:space:]' < "$KEY_FILE")"
else
  echo "No API key: put it in $KEY_FILE (chmod 600) or set FCC_KIOSK_API_KEY" >&2
  exit 1
fi

json() { python3 -c 'import json,sys; print(json.dumps(dict(zip(sys.argv[1::2], sys.argv[2::2]))))' "$@"; }

call() { # method path body
  local out code
  out="$(curl -sS -w '\n%{http_code}' -X "$1" "$SERVER$2" -H 'Content-Type: application/json' --data-binary "$3")"
  code="${out##*$'\n'}"; out="${out%$'\n'*}"
  echo "$out"
  [[ "$code" =~ ^2 ]] || { echo "HTTP $code" >&2; exit 1; }
}

cmd="${1:-}"; shift || true
case "$cmd" in
  list)
    screen="${1:-A}"
    curl -sS --get "$SERVER/urls" \
      --data-urlencode "fccApiKey=$KEY" --data-urlencode "processTemplates=false" \
      --data-urlencode "includeDisabled=true" --data-urlencode "screen=$screen" \
      | python3 -c 'import json,sys
for u in json.load(sys.stdin):
    print(("  " if u.get("enabled",True) else "x ")+u["id"].ljust(32)+u["title"].ljust(40)+u["url"])'
    ;;
  add)
    [[ $# -ge 3 ]] || { echo "usage: kiosk.sh add <id> <title> <url> [screen]" >&2; exit 1; }
    call POST /add-url "$(json id "$1" title "$2" url "$3" fccApiKey "$KEY" screen "${4:-A}")"
    ;;
  remove)
    [[ $# -ge 1 ]] || { echo "usage: kiosk.sh remove <id> [screen]" >&2; exit 1; }
    call DELETE /remove-url "$(json id "$1" fccApiKey "$KEY" screen "${2:-A}")"
    ;;
  show)
    [[ $# -ge 1 ]] || { echo "usage: kiosk.sh show <id> [screen]" >&2; exit 1; }
    call POST /change-url "$(json id "$1" fccApiKey "$KEY" screen "${2:-A}")"
    ;;
  *)
    sed -n '2,12p' "$0"; exit 1 ;;
esac
