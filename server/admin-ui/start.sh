#!/usr/bin/env sh
# Starts the admin page on http://127.0.0.1:4215 (the backend must be running).
cd "$(dirname "$0")" || exit 1
# Angular needs Node 24; use the nvm copy for this script only, when it is there.
if [ -n "$LOCALAPPDATA" ]; then
  NODE24="$(cygpath -u "$LOCALAPPDATA")/nvm/v24.22.3"
  [ -x "$NODE24/node.exe" ] && PATH="$NODE24:$PATH"
fi
export NG_CLI_ANALYTICS=false
# WSM serves the Network page. It starts closed and waits in the tray; build it with wsm/README.md.
[ -x ../../wsm/out/WSM.exe ] && (../../wsm/out/WSM.exe --quiet >/dev/null 2>&1 &)
[ -d node_modules ] || npm ci || exit 1
exec npm start
