#!/usr/bin/env bash
# One-time setup on the Raspberry Pi. Run from the repo:  sudo deploy/install.sh
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Please run with sudo"; exit 1; }
USER_NAME=${SUDO_USER:-pi}
USER_HOME=$(getent passwd "$USER_NAME" | cut -d: -f6)
REPO=$(cd "$(dirname "$0")/.." && pwd)
CONFIG_TXT=/boot/firmware/config.txt
[ -f "$CONFIG_TXT" ] || CONFIG_TXT=/boot/config.txt

echo "==> Installing packages"
apt-get update
# EGL/GBM: pygame draws via kmsdrm, which Pi OS Lite lacks by default
apt-get install -y python3-pygame python3-mutagen python3-gpiozero python3-lgpio \
    libegl1 libegl-mesa0 libgles2 libgbm1 libgl1-mesa-dri

echo "==> Configuring audio in $CONFIG_TXT (backup: $CONFIG_TXT.musicbox.bak)"
cp -n "$CONFIG_TXT" "$CONFIG_TXT.musicbox.bak"
sed -i 's/^dtparam=audio=on/#dtparam=audio=on/' "$CONFIG_TXT"          # no onboard audio
sed -i 's/^dtoverlay=vc4-kms-v3d$/dtoverlay=vc4-kms-v3d,noaudio/' "$CONFIG_TXT"  # no HDMI audio
if ! grep -qxF "dtoverlay=hifiberry-dac" "$CONFIG_TXT"; then
    printf '\n[all]\n# Music box: PCM5102A I2S DAC\ndtoverlay=hifiberry-dac\n' >> "$CONFIG_TXT"
fi
install -m 644 "$REPO/deploy/asound.conf" /etc/asound.conf

echo "==> Creating folders for $USER_NAME"
sudo -u "$USER_NAME" mkdir -p "$USER_HOME/Music" "$USER_HOME/.config/musicbox"
if [ ! -f "$USER_HOME/.config/musicbox/config.json" ]; then
    sudo -u "$USER_NAME" cp "$REPO/config.example.json" "$USER_HOME/.config/musicbox/config.json"
fi

echo "==> Installing service"
sed -e "s|@USER@|$USER_NAME|" -e "s|@REPO@|$REPO|" "$REPO/deploy/musicbox.service" \
    > /etc/systemd/system/musicbox.service
systemctl daemon-reload
systemctl enable musicbox.service

echo
echo "Done. Reboot to start the music box:  sudo reboot"
