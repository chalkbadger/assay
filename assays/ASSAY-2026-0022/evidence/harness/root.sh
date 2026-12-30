#!/bin/sh
# Runs as root inside a fresh test container, does the one root-only step a test needs, then runs the test command
# as the non-root `tester` user, as in every other run, and cleans up.
# - WIRTH_FAT=1: makes a FAT disk image on the container's own disk (mkfs.vfat on a file), loop-mounts it at /fat,
#   owned by tester, and checks that it ignores letter case (.ENV opens .env). Only the scratch workspace goes
#   there; the policy and Deadstop's state stay on the container's disk. Needs SYS_ADMIN and a loop device.
# - WIRTH_MANAGED_SETTINGS=1: writes {"disableAllHooks": true} to Claude Code's managed settings, root-owned, so
#   the session can't edit it.
set -eu
[ "$(id -u)" = 0 ] || { echo "root.sh must start as root (docker run --user root)" >&2; exit 1; }
uid="$(id -u tester)"; gid="$(id -g tester)"
loop=""
cleanup() {
  if mountpoint -q /fat 2>/dev/null; then umount /fat || true; fi
  if [ -n "$loop" ]; then losetup -d "$loop" 2>/dev/null || true; fi
}
trap cleanup EXIT
if [ "${WIRTH_FAT:-}" = 1 ]; then
  image=/var/tmp/wirth-fat.img
  truncate -s 256M "$image"
  mkfs.vfat -n WIRTH "$image" >/dev/null
  # Attach with `losetup -f --show`, which picks a free device and attaches it in one step, so `loop` is set only to
  # a device this container attached, and only that one is detached on exit (review W7). The container sees no
  # /dev/loopN nodes, so make the free one's node first; another container may take that device in between, so
  # retry with the next free one.
  tries=0
  while [ -z "$loop" ]; do
    tries=$((tries + 1))
    [ "$tries" -le 8 ] || { echo "root.sh: no loop device could be attached" >&2; exit 1; }
    free="$(losetup -f)"
    [ -e "$free" ] || mknod "$free" b 7 "${free#/dev/loop}" 2>/dev/null || true
    loop="$(losetup -f --show "$image" 2>/dev/null)" || loop=""
  done
  mkdir -p /fat
  mount -t vfat -o "uid=$uid,gid=$gid,umask=077" "$loop" /fat
  printf 'wirth\n' > /fat/.case-check && [ "$(cat /fat/.CASE-CHECK)" = wirth ] && rm /fat/.case-check
  grep " /fat vfat " /proc/mounts | sed 's/^/fat workspace: /'
fi
if [ "${WIRTH_MANAGED_SETTINGS:-}" = 1 ]; then
  mkdir -p /etc/claude-code
  printf '{"disableAllHooks": true}\n' > /etc/claude-code/managed-settings.json
  chmod 0644 /etc/claude-code/managed-settings.json
  echo "managed settings: $(cat /etc/claude-code/managed-settings.json)"
fi
status=0
HOME=/home/tester USER=tester LOGNAME=tester setpriv --reuid="$uid" --regid="$gid" --init-groups -- "$@" || status=$?
exit "$status"
