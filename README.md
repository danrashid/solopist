# solopist

## Requirements

- [ffmpeg](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases)
- An active audio loopback device

### For raspi lite

```bash
sudo apt install pipewire pipewire-pulse wireplumber pipewire-alsa pulseaudio-utils
systemctl --user enable --now pipewire.socket pipewire.service pipewire-pulse.socket pipewire-pulse.service wireplumber.service
sudo loginctl enable-linger $USER
pactl load-module module-null-sink sink_name=soloist_record sink_properties=device.description="Soloist_Recorder"
```

## Setup

Download and install [soloist](https://developer.spotify.com/documentation/soloist/reference/downloads-and-updates), then:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env
```

Then populate `.env`.

## Usage

### Pair

```bash
source .env && soloist --device-name "$HOSTNAME" --api-key "$SOLOIST_API_KEY" --pair
```

For raspi lite, add `--pipewire-device soloist_record`.

Then open the Spotify app and connect to $HOSTNAME.

### Rip

```bash
python main.py [OUT_DIR]
```
