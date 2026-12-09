#!/usr/bin/env bash
# Cromwell's Docker backend shells out to `docker`; broadinstitute/cromwell images ship without the CLI.
# Download a Linux static client and verify it against Docker's per-file .sha256 on the same origin.
# download.docker.com has no SHA256SUMS file; it publishes <file>.sha256 for current releases only.
set -euo pipefail
ROOT="${1:?repo root}"
OUT="$ROOT/.cache/docker-cli-static/docker"
VER="${DOCKER_STATIC_VERSION:-29.10.1}"
ARCH="${DOCKER_STATIC_ARCH:-x86_64}"
STAMP="$(dirname "$OUT")/docker-cli.version"
PINNED_SHA="$(awk -F= -v k="Docker-cli-sha256-${ARCH}" '$0 ~ "^"k"=" {print $2; exit}' "$ROOT/PINNED_VERSIONS.txt" 2>/dev/null || true)"
PINNED_SHA="${PINNED_SHA// /}"
mkdir -p "$(dirname "$OUT")"
if [[ -f "$OUT" && -x "$OUT" && -f "$STAMP" && "$(cat "$STAMP")" == "${ARCH}:${VER}" ]]; then
  exit 0
fi
rm -f "$OUT"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
BASE="https://download.docker.com/linux/static/stable/${ARCH}"
TGZ="$tmp/docker-${VER}.tgz"
echo "[docker-cli] fetching static client ${ARCH} ${VER}..."
curl -fsSL -o "$TGZ" "${BASE}/docker-${VER}.tgz"
if ! curl -fsSL -o "$tmp/checksum" "${BASE}/docker-${VER}.tgz.sha256"; then
  echo "[docker-cli] no docker-${VER}.tgz.sha256 on download.docker.com; set DOCKER_STATIC_VERSION to a current release" >&2
  exit 1
fi
python3 - "$TGZ" "$tmp/checksum" "$PINNED_SHA" <<'PY'
import hashlib, pathlib, re, sys
tgz = pathlib.Path(sys.argv[1])
checksum = pathlib.Path(sys.argv[2])
pinned = sys.argv[3].strip()
got = hashlib.sha256(tgz.read_bytes()).hexdigest()
m = re.search(r"\b([0-9a-fA-F]{64})\b", checksum.read_text(encoding="utf-8", errors="replace"))
if m is None:
    raise SystemExit(f"no SHA-256 in {tgz.name}.sha256")
expect = m.group(1).lower()
if got != expect:
    raise SystemExit(f"sha256 mismatch: {got} != {expect}")
if pinned and got != pinned:
    raise SystemExit(f"pinned SHA mismatch: {got} != {pinned}")
print(f"[docker-cli] sha256 ok {got}")
PY
tar -xz -C "$tmp" -f "$TGZ"
mv "$tmp/docker/docker" "$OUT"
chmod +x "$OUT"
printf '%s\n' "${ARCH}:${VER}" >"$STAMP"
