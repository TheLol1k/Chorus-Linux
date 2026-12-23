#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCHISO_DIR="${ROOT_DIR}/archiso"
WORK_DIR="${ROOT_DIR}/work"
OUT_DIR="${ROOT_DIR}/out"

if ! command -v mkarchiso &>/dev/null; then
  echo "ERROR: mkarchiso not found. Install archiso first:"
  echo "  sudo pacman -S --needed archiso"
  exit 1
fi

if [ "$(id -u)" -ne 0 ]; then
  echo "ERROR: Please run build-iso.sh with sudo:"
  echo "  sudo ./scripts/build-iso.sh"
  exit 1
fi

# Sync branding assets & browser screenshots into Calamares branding folder inside airootfs
BRAND_DIR="${ARCHISO_DIR}/airootfs/etc/choros-calamares/branding/choros"
mkdir -p "${BRAND_DIR}/browsers"
cp -f "${ROOT_DIR}/assets/choros-logo.svg" "${BRAND_DIR}/choros-logo.svg"
cp -f "${ROOT_DIR}/assets/choros-logo.jpg" "${BRAND_DIR}/choros-logo.jpg"
cp -f "${ROOT_DIR}/assets/browsers/"* "${BRAND_DIR}/browsers/"

# Embed local choros repo inside Live ISO so offline/local packages install smoothly
mkdir -p "${ARCHISO_DIR}/airootfs/opt/choros-repo"
cp -f "${ROOT_DIR}/repo/"* "${ARCHISO_DIR}/airootfs/opt/choros-repo/"

# Ensure repo exists
if [ ! -f "${ROOT_DIR}/repo/choros.db.tar.gz" ]; then
  echo "ERROR: Local repository missing. Run ./scripts/build-repo.sh first (without sudo)."
  exit 1
fi

rm -rf "${WORK_DIR}"
mkdir -p "${OUT_DIR}"

echo "==> Building ChorOS (Linux Chorus) Live ISO..."
mkarchiso -v -w "${WORK_DIR}" -o "${OUT_DIR}" "${ARCHISO_DIR}"

echo "==> Done! ISO image(s) in ${OUT_DIR}:"
if [ -n "${SUDO_USER:-}" ]; then
  chown -R "${SUDO_USER}:${SUDO_USER}" "${OUT_DIR}"
fi
ls -lh "${OUT_DIR}"/*.iso
