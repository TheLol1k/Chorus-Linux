#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISO_FILE="$(ls -t "${ROOT_DIR}/out/"*.iso 2>/dev/null | head -n1 || true)"
DISK_IMG="${ROOT_DIR}/out/choros-test-disk.qcow2"

if ! command -v qemu-system-x86_64 &>/dev/null; then
  echo "ERROR: QEMU not found. Install it first:"
  echo "  sudo pacman -S --needed qemu-desktop edk2-ovmf"
  exit 1
fi

if [ -z "${ISO_FILE}" ]; then
  echo "ERROR: No ISO found in ${ROOT_DIR}/out/. Build it first with sudo ./scripts/build-iso.sh"
  exit 1
fi

if [ ! -f "${DISK_IMG}" ]; then
  qemu-img create -f qcow2 "${DISK_IMG}" 32G
fi

OVMF_CODE="/usr/share/edk2/x64/OVMF_CODE.4m.fd"
[ -f "${OVMF_CODE}" ] || OVMF_CODE="/usr/share/edk2-ovmf/x64/OVMF_CODE.fd"

echo "==> Booting ${ISO_FILE} in QEMU/KVM (UEFI)..."
qemu-system-x86_64 \
  -enable-kvm \
  -m 4096 \
  -smp 4 \
  -cpu host \
  -bios "${OVMF_CODE}" \
  -cdrom "${ISO_FILE}" \
  -drive file="${DISK_IMG}",format=qcow2,if=virtio \
  -vga virtio \
  -display gtk,gl=on \
  -net nic,model=virtio \
  -net user
