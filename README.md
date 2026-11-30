# solopist

## Setup

Download and install [soloist_release_x86_64](https://soloist-builds.spotifycdn.com/soloist_release_x86_64.tar.gz), then:

```bash
sudo apt install ffmpeg pavucontrol
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py [OUT_DIR] < tracks.txt
```

### Prime

```bash
pactl list short sources
pactl set-default-source [SOURCE]
```

### Pair

```bash
soloist --device-name "$HOSTNAME" --api-key "$SOLOIST_API_KEY" --pair
```

Then connect to $HOSTNAME via Spotify app

### Play

```bash
soloist --device-name "$HOSTNAME" --api-key "$SOLOIST_API_KEY" --single-track spotify:track:2073QOEC8rBtSyTsRyaWiP --ws 127.0.0.1:9090
```

### Get metadata

```bash
soloist ctl now --json
```

```json
{
  ...,
  "item": {
    "uri": "spotify:track:2073QOEC8rBtSyTsRyaWiP",
    "entity_type": "track",
    "decorations": {
      "identity": { "name": "I Can Change" },
      "visual_identity": {
        "cover": [
          ...,
          {
            "url": "https://i.scdn.co/image/ab67616d0000b273ee0d0dce888c6c8a70db6e8b",
            "size": "xlarge"
          }
        ]
      },
      "parent": {
        "entity": {
          "uri": "spotify:album:4hnqM0JK4CM1phwfq1Ldyz",
          "entity_type": "album",
          "decorations": { "identity": { "name": "This Is Happening" } }
        }
      },
      "creators": [
        {
          "entity": {
            "uri": "spotify:artist:066X20Nz7iquqkkCW6Jxy6",
            "entity_type": "artist",
            "decorations": { "identity": { "name": "LCD Soundsystem" } }
          }
        }
      ],
      "playback": { "duration_ms": 352003, "content_ratings": [] }
    }
  },
  ...
}
```
