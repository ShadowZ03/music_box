#!/usr/bin/env bash
# Boot splash: a 1950s radio dial with a name on it, shown while the Pi boots.
# Run from the repo:  sudo deploy/splash.sh "Melody"
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Please run with sudo"; exit 1; }
NAME=${1:-Music Box}
REPO=$(cd "$(dirname "$0")/.." && pwd)
BOOT=/boot/firmware
[ -d "$BOOT" ] || BOOT=/boot
THEME=/usr/share/plymouth/themes/pix

echo "==> Installing the splash screen (Plymouth, Raspberry Pi theme)"
apt-get install -y rpd-plym-splash

echo "==> Drawing the splash for \"$NAME\""
cp -n "$THEME/splash.png" "$THEME/splash.png.orig" 2>/dev/null || true
python3 "$REPO/deploy/make_splash.py" "$NAME" "$THEME/splash.png"

echo "==> Turning it on (backups: *.musicbox.bak)"
cp -n "$BOOT/cmdline.txt" "$BOOT/cmdline.txt.musicbox.bak"
cp -n "$BOOT/config.txt" "$BOOT/config.txt.musicbox.bak"
if command -v raspi-config >/dev/null; then
    raspi-config nonint do_boot_splash 0 || true
fi
command -v plymouth-set-default-theme >/dev/null && plymouth-set-default-theme pix
# cmdline.txt is one line: add each option once
for opt in quiet splash plymouth.ignore-serial-consoles logo.nologo vt.global_cursor_default=0 loglevel=3; do
    grep -qE "(^| )$opt( |$)" "$BOOT/cmdline.txt" || sed -i "1 s/\$/ $opt/" "$BOOT/cmdline.txt"
done
grep -qx "disable_splash=1" "$BOOT/config.txt" || printf '\n[all]\ndisable_splash=1\n' >> "$BOOT/config.txt"

if command -v update-initramfs >/dev/null && ls "$BOOT"/initramfs* >/dev/null 2>&1; then
    echo "==> Rebuilding the initramfs"
    update-initramfs -u
fi

echo
echo "Done. Reboot to see it:  sudo reboot"
echo "To change the name later, run this again with a new name."
