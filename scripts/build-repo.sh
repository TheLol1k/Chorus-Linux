#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="${ROOT_DIR}/repo"
PKG_DIR="${ROOT_DIR}/packages"
WITH_BROWSERS=false

for arg in "$@"; do
  case "$arg" in
    --with-browsers) WITH_BROWSERS=true ;;
  esac
done

mkdir -p "${REPO_DIR}"

CORE_PKGS=(
  choros-branding
  choros-wallpapers
  choros-limine-theme
  choros-hyprland
  choros-settings
  choros-welcome
  choros-store
  choros-installer
)

for pkg in "${CORE_PKGS[@]}"; do
  echo "==> Building ${pkg}..."
  (
    cd "${PKG_DIR}/${pkg}"
    rm -f ./*.pkg.tar.zst
    makepkg -fc --nodeps --noconfirm
    rm -f "${REPO_DIR}/${pkg}"-*.pkg.tar.zst
    cp -f ./*.pkg.tar.zst "${REPO_DIR}/"
  )
done

if [ "${WITH_BROWSERS}" = true ]; then
  for pkg in astra-browser-bin astra-lite-bin; do
    echo "==> Building ${pkg}..."
    (
      cd "${PKG_DIR}/${pkg}"
      rm -f ./*.pkg.tar.zst
      makepkg -fc --nodeps --noconfirm
      rm -f "${REPO_DIR}/${pkg}"-*.pkg.tar.zst
      cp -f ./*.pkg.tar.zst "${REPO_DIR}/"
    )
  done

  echo "==> Downloading official Floria Browser Arch package..."
  FLORIA_URL="https://github.com/BellienSystem/Floria-Browser/releases/download/v1.1-build.1/floria-bin-1.1-1-x86_64.pkg.tar.zst"
  curl -fsSL "${FLORIA_URL}" -o "${REPO_DIR}/floria-bin-1.1-1-x86_64.pkg.tar.zst"
fi

echo "==> Updating choros pacman repository database..."
rm -f "${REPO_DIR}"/choros.db* "${REPO_DIR}"/choros.files*
repo-add "${REPO_DIR}/choros.db.tar.gz" "${REPO_DIR}"/*.pkg.tar.zst

echo "==> Repository ready at ${REPO_DIR}:"
ls -lh "${REPO_DIR}"
