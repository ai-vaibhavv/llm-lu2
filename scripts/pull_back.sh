#!/usr/bin/env bash
# Pull one run folder back from molab, sha256-checked (MOLAB.md, end of session).
# Usage: scripts/pull_back.sh SANDBOX_URL TOKEN_FILE REMOTE_RUNS_DIR RUN LOCAL_DIR
set -euo pipefail

usage="usage: pull_back.sh SANDBOX_URL TOKEN_FILE REMOTE_RUNS_DIR RUN LOCAL_DIR"
[ $# -eq 5 ] || { echo "$usage" >&2; exit 1; }
url="${1%/}"; token_file="$2"; remote_dir="$3"; run="$4"; local_dir="$5"
execute="${MARIMO_EXECUTE:-$HOME/.claude/skills/marimo-pair/scripts/execute-code.sh}"
MARIMO_TOKEN="$(cat "$token_file")"
export MARIMO_TOKEN

remote_python=$(cat <<EOF
import hashlib, os, re, subprocess
import marimo as mo
os.chdir("$remote_dir")
tarball = "/marimo/work/pull_$run.tgz"
subprocess.run(["tar", "czf", tarball, "$run"], check=True)
data = open(tarball, "rb").read()
link = re.search(r"@file/[^&\"']+", mo.download(data=data, filename="$run.tgz").text).group(0)
print("PULL", link, hashlib.sha256(data).hexdigest(), len(data))
EOF
)
answer=$(bash "$execute" --url "$url" -c "$remote_python" 2>/dev/null | grep '^PULL ')
[ -n "$answer" ] || { echo "pull_back: molab side failed for $run" >&2; exit 1; }
read -r _ link remote_sha size <<<"$answer"

mkdir -p "$local_dir"
tarball="$local_dir/$run.tgz"
curl -sf -H "Authorization: Bearer $MARIMO_TOKEN" -o "$tarball" "$url/$link"
local_sha=$(sha256sum "$tarball" | cut -d' ' -f1)
[ "$local_sha" = "$remote_sha" ] || { echo "pull_back: sha256 mismatch for $run" >&2; exit 1; }
tar xzf "$tarball" -C "$local_dir" && rm "$tarball"
echo "pulled $run ($size bytes, sha256 $remote_sha) -> $local_dir"
