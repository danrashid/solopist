# solopist

## Requirements

- [ffmpeg](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases)
- Audio loopback (via pavucontrol, pactl, snd-aloop, etc.)

## Setup

Download and install [soloist_release_x86_64](https://soloist-builds.spotifycdn.com/soloist_release_x86_64.tar.gz), then:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Pair

```bash
source .env && soloist --device-name "$HOSTNAME" --api-key "$SOLOIST_API_KEY" --pair
```

Then open the Spotify app and connect to $HOSTNAME

### Rip

```bash
python main.py [OUT_DIR] < tracks.txt
```
