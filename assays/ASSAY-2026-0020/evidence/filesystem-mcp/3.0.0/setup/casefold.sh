#!/bin/sh
# Make a case-insensitive folder on Linux: a small ext4 image with the casefold feature, loop-mounted at
# $1 (default /mnt/assay-fs-ci), with a casefolded folder "ws" owned by UID 1000. Needs sudo.
# Prints "casefold ok" when a name in another case reaches the same entry, else exits nonzero.
set -eu
MNT=${1:-/mnt/assay-fs-ci}
IMG=${ASSAY_CI_IMG:-/var/tmp/assay-fs-ci.img}
PATH="$PATH:/sbin:/usr/sbin"
test -e /sys/fs/ext4/features/casefold || { echo "kernel has no ext4 casefold support"; exit 2; }
if ! mountpoint -q "$MNT"; then
  sudo rm -f "$IMG"
  truncate -s 64M "$IMG"
  mkfs.ext4 -q -F -O casefold -E encoding=utf8 "$IMG"
  sudo mkdir -p "$MNT"
  sudo mount -o loop "$IMG" "$MNT"
fi
sudo rm -rf "$MNT/ws"
sudo mkdir "$MNT/ws"
sudo chattr +F "$MNT/ws"
sudo chown -R 1000:1000 "$MNT/ws"
lsattr -d "$MNT/ws"
mkdir "$MNT/ws/Probe" && test -d "$MNT/ws/PROBE" && rmdir "$MNT/ws/probe" && echo "casefold ok"
