# solopist

## Requirements

- [ffmpeg](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases)
- Audio loopback. For raspi lite:

```bash
sudo apt install pipewire pipewire-pulse wireplumber pipewire-alsa pulseaudio-utils
systemctl --user enable --now pipewire.socket pipewire.service pipewire-pulse.socket pipewire-pulse.service wireplumber.service
sudo loginctl enable-linger $USER
pactl load-module module-null-sink sink_name=soloist_record sink_properties=device.description="Soloist_Recorder"
```

## Setup

Download and install [soloist_release_x86_64](https://soloist-builds.spotifycdn.com/soloist_release_x86_64.tar.gz), then:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Pair

Omit `--pipewire-device` if not using the raspi lite loopback:

```bash
source .env && soloist --device-name "$HOSTNAME" --api-key "$SOLOIST_API_KEY" --pipewire-device "soloist_record" --pair
```

Then open the Spotify app and connect to $HOSTNAME

### Rip

```bash
python main.py [OUT_DIR] < tracks.txt
```
