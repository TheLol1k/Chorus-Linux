#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISO_FILE="$(ls -t "${ROOT_DIR}/out/"*.iso 2>/dev/null | head -n1 || true)"
VM_DIR="${HOME}/.cache/choros-vm"
DISK_IMG="${VM_DIR}/choros-test-disk.qcow2"
VARS_IMG="${VM_DIR}/OVMF_VARS.4m.fd"

if ! command -v qemu-system-x86_64 &>/dev/null; then
  echo "ERROR: QEMU not found. Install it first:"
  echo "  sudo pacman -S --needed qemu-desktop edk2-ovmf"
  exit 1
fi

if [ -z "${ISO_FILE}" ]; then
  echo "ERROR: No ISO found in ${ROOT_DIR}/out/. Build it first with sudo ./scripts/build-iso.sh"
  exit 1
fi

mkdir -p "${VM_DIR}"

if [ ! -f "${DISK_IMG}" ]; then
  qemu-img create -f qcow2 "${DISK_IMG}" 32G
fi

OVMF_CODE="/usr/share/edk2/x64/OVMF_CODE.4m.fd"
OVMF_VARS_SRC="/usr/share/edk2/x64/OVMF_VARS.4m.fd"
if [ ! -f "${VARS_IMG}" ] && [ -f "${OVMF_VARS_SRC}" ]; then
  cp "${OVMF_VARS_SRC}" "${VARS_IMG}"
fi

KVM_FLAG=""
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
  KVM_FLAG="-enable-kvm -cpu host"
else
  echo "WARNING: /dev/kvm not available — running in slow software emulation!"
  echo "Tip: Enable SVM/VT-x in BIOS or run: sudo modprobe kvm_amd (or kvm_intel) && sudo chmod 666 /dev/kvm"
fi

echo "==> Booting ${ISO_FILE} in QEMU (UEFI q35)..."
qemu-system-x86_64 \
  -machine q35 \
  ${KVM_FLAG} \
  -m 4096 \
  -smp 4 \
  -drive if=pflash,format=raw,readonly=on,file="${OVMF_CODE}" \
  -drive if=pflash,format=raw,file="${VARS_IMG}" \
  -cdrom "${ISO_FILE}" \
  -drive file="${DISK_IMG}",format=qcow2,if=virtio \
  -vga virtio \
  -device virtio-tablet-pci \
  -display gtk \
  -net nic,model=virtio \
  -net user
