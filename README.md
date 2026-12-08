# Music Box

A kid-friendly, battery-powered music player with a 5" touch screen, built on a
Raspberry Pi Zero 2 W. Music is played from the SD card. It needs no internet,
Bluetooth or app.

**Features**
- Album grid with cover art. Swipe or tap the arrows to change page. An "All songs" tile plays everything.
- Big play/pause, next and previous buttons, a volume bar, and a seek bar you can tap.
- **Shuffle**.
- **Resume**: the box remembers the album, song, position and volume across power-offs.
- **Battery indicator**, with a lightning bolt while charging and a low-battery warning.
- **Wake-up alarm**: the music fades in. The PiSugar can also switch the box on at alarm time.
- **Kid-safe volume cap**, set in a config file the kid can't reach.
- **Grown-up settings** (alarm, rescan music) open only after **holding the gear for 2 s**.
- The screen blanks after 60 s idle. The first tap only wakes it.

## Parts

| Part | Notes |
|---|---|
| Raspberry Pi Zero 2 W | + microSD card, 16 GB or more |
| 5" 800×480 HDMI screen, USB capacitive touch | + mini-HDMI→HDMI cable, micro-USB→USB cable |
| PiSugar 3 Plus (5000 mAh) | Battery, charging, power button, real-time clock |
| PCM5102A I2S DAC board | Audio out |
| PAM8403 2×3 W amp board | Speakers |
| 2× 3 W 4 Ω speakers (40–50 mm) | |
| 3.5 mm stereo jack with switch (5-pin) | Unplugged: speakers. Plugged in: headphones |
| 470–1000 µF capacitor (10 V or higher) | Across the amp's power to cut hiss |
| Wire: 20 AWG for power and speakers, 22–26 AWG for signals | |

## Wiring

Pin numbers are **physical header pins** on the Pi.

**PiSugar 3 Plus:** it mounts under the Pi Zero and touches the pads through
spring pins; screw it on. It powers the Pi and uses I2C on pins 3 and 5. Charge it
through the PiSugar's USB-C port. The box keeps playing while charging.

**PCM5102A DAC → Pi**

| DAC pin | Pi pin |
|---|---|
| VIN | 5 V (pin 4) |
| GND | GND (pin 6) |
| BCK | GPIO18 (pin 12) |
| LCK / LRCK | GPIO19 (pin 35) |
| DIN | GPIO21 (pin 40) |
| SCK | GND, or bridge the SCK pads on the board |

> On the back of the purple DAC board, check the solder bridges: **H1L (FLT) = L,
> H2L (DEMP) = L, H3L (XSMT) = H, H4L (FMT) = L**. If XSMT isn't set to H, there is
> **no sound**. Some boards ship with them unsoldered.

**DAC → headphone jack → amp**

| From | To |
|---|---|
| DAC LOUT | Jack L (tip) |
| DAC ROUT | Jack R (ring) |
| DAC AGND | Jack ground (sleeve) |
| Jack L switch pin | Amp L input |
| Jack R switch pin | Amp R input |
| DAC AGND | Amp input ground (⊥) |

> To find the jack's switch pins: with nothing plugged in, use a multimeter to find
> the two pins that connect to the L and R pins. Plug a cable in and that connection
> should break. Twist the three amp-input wires together to reduce hum.

**PAM8403 amp**

| Amp pin | Connect to |
|---|---|
| + / VCC (5 V) | Pi 5 V (pin 2) |
| − / GND | Pi GND (pin 9) |
| L+ / L− | Left speaker (only) |
| R+ / R− | Right speaker (only) |

> ⚠ Never connect a speaker wire to ground, or one speaker's − to the other's −.
> This amp's outputs are not ground-referenced, and doing so can destroy it.
> Put the capacitor across the amp's 5 V and GND (watch the polarity).

**Screen:** connect HDMI to the Pi's mini-HDMI port. Connect the screen's touch USB
to the Pi's **USB** port, the inner one, not "PWR IN". That cable also powers the
screen.

## Setting up the Pi

1. Flash **Raspberry Pi OS Lite (64-bit)** with Raspberry Pi Imager. In the Imager
   settings, set a username, your Wi-Fi and **enable SSH**.
2. Boot, then log in over SSH:
   ```bash
   sudo apt-get install -y git
   ```
   ```bash
   git clone https://github.com/ShadowZ03/music_box.git && cd music_box
   ```
   ```bash
   sudo deploy/install.sh
   ```
3. Install the PiSugar software by following PiSugar's guide (`pisugar-power-manager`,
   https://github.com/PiSugar/pisugar-power-manager-rs). Then open its web page
   (`http://<pi-address>:8421`) and:
   - **Sync the clock**: Pi → RTC, while the Pi has internet. After this the box
     keeps time without Wi-Fi.
   - Turn on **safe shutdown** at about 5 % battery. The app saves its place when it
     is shut down.
   - Set a long press of the power button to **shut down**.
4. Copy music in (see below), then run:
   ```bash
   sudo reboot
   ```

If the screen picture is wrong, add `video=HDMI-A-1:800x480M@60` to the end of the
single line in `/boot/firmware/cmdline.txt`.

## Adding music

Put one folder per album in `~/Music`. Loose files show up as a "Songs" album.

```
Music/
  Bedtime Songs/
    01 - Twinkle Twinkle.mp3
    02 - Brahms Lullaby.mp3
    cover.jpg            <- optional; else art inside the MP3 is used
  Dance Party/
    ...
```

MP3, OGG, FLAC and WAV are supported. To copy music, use **SFTP** with WinSCP or
FileZilla (host = the Pi's address, your Pi username and password). This only needs
your home Wi-Fi, not the internet. Then hold the gear and tap **Rescan music**.

## Settings

Edit `~/.config/musicbox/config.json` (see `config.example.json`), then run:

```bash
sudo systemctl restart musicbox
```

| Setting | Default | Meaning |
|---|---|---|
| `max_volume` | 0.7 | **Kid-safe cap.** Lower it if the speakers are too loud at the top step |
| `volume_steps` / `start_volume_step` | 10 / 5 | Volume bar size and starting step |
| `screen_timeout_s` | 60 | Blank the screen after this many idle seconds (0 = never) |
| `screen_off_cmd` / `screen_on_cmd` | "" | Optional commands to switch the backlight, if your screen supports it |
| `autoplay_on_boot` | false | Start playing right after power-on, instead of waiting for a tap on play |
| `alarm_ramp_s` | 30 | Alarm fade-in time |
| `parent_hold_s` | 2.0 | How long to hold the gear to open settings |

## Testing on a PC

```bash
python -m venv .venv && .venv/bin/pip install pygame mutagen pytest ruff
```
```bash
.venv/bin/python -m musicbox --windowed --music /path/to/some/mp3s
```

The mouse works like touch. Keyboard: space = play/pause, ←/→ = previous/next,
↑/↓ = volume, S = shuffle, A = test the alarm, Esc = quit.

```bash
.venv/bin/pytest
```
```bash
.venv/bin/ruff check .
```

## Troubleshooting

- **No sound**:
  - Check the DAC's XSMT bridge.
  - `aplay -l` should list `sndrpihifiberry`.
  - Test with `speaker-test -c2 -t wav`.
- **Hiss or whine from the speakers**: add the capacitor at the amp, shorten or twist
  the amp-input wires, and keep them away from the Pi.
- **Touch does nothing**: make sure the touch cable is in the Pi's data USB port.
  `journalctl -u musicbox -f` shows the logs.
- **Battery shows "--"**: `pisugar-server` isn't running.
- **Wrong time**: sync the RTC from the PiSugar web page.

## Code layout

| File | What it does |
|---|---|
| `musicbox/app.py` | Main loop, touch input, screen blanking, battery polling, alarm |
| `musicbox/ui.py` | Screens and drawing (all icons are drawn in code) |
| `musicbox/player.py` | Queue, shuffle, resume position, volume and fade (no UI) |
| `musicbox/library.py` | Album scanning and cover art |
| `musicbox/pisugar.py` | Battery, charging and RTC via `pisugar-server` |
| `musicbox/alarm.py`, `state.py`, `config.py` | Alarm, saved state, settings |
| `deploy/` | Install script, systemd service, ALSA config |
