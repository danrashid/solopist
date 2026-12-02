from dotenv import load_dotenv
from mutagen.easymp4 import EasyMP4
from mutagen.mp4 import MP4, MP4Cover
import numpy as np
import requests
import sounddevice as sd

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

load_dotenv()

OUT_DIR = sys.argv[1]
HOSTNAME = socket.gethostname()
SOLOIST_API_KEY = os.getenv("SOLOIST_API_KEY")
WS = os.getenv("WS")
SAMPLERATE = 48000


def capture(chunks, stream, track_id, out_file):
    chunks.clear()
    stream.start()

    player = subprocess.Popen(
        [
            "soloist",
            "--device-name",
            HOSTNAME,
            "--api-key",
            SOLOIST_API_KEY,
            "--single-track",
            f"spotify:track:{track_id}",
            "--ws",
            WS,
        ]
    )

    time.sleep(10)  # Wait for player to start
    ctl_now = subprocess.run(
        ["soloist", "ctl", "now", "--json"], text=True, capture_output=True
    )
    metadata = json.loads(ctl_now.stdout)["item"]["decorations"]

    player.wait()
    stream.stop()

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "f32le",
        "-ar",
        str(SAMPLERATE),
        "-ac",
        "2",
        "-i",
        "pipe:0",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        out_file,
    ]
    ffmpeg = subprocess.Popen(
        ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL
    )
    audio = np.concatenate(chunks, axis=0)
    ffmpeg.communicate(input=audio.tobytes())
    ffmpeg.wait()

    return metadata


def annotate(metadata, out_file):
    easy_mp4 = EasyMP4(out_file)
    easy_mp4["title"] = metadata["identity"]["name"]
    easy_mp4["album"] = metadata["parent"]["entity"]["decorations"]["identity"]["name"]
    easy_mp4["artist"] = ", ".join(
        [c["entity"]["decorations"]["identity"]["name"] for c in metadata["creators"]]
    )
    easy_mp4.save()

    cover_url = next(
        (
            c["url"]
            for c in metadata["visual_identity"]["cover"]
            if c["size"] == "xlarge"
        ),
        None,
    )
    r = requests.get(cover_url)
    r.raise_for_status()
    mp4 = MP4(out_file)
    mp4["covr"] = [MP4Cover(r.content, imageformat=MP4Cover.FORMAT_JPEG)]
    mp4.save()


def main():
    chunks = []

    def callback(indata, frames, time, status):
        chunks.append(indata.copy())

    with sd.InputStream(samplerate=SAMPLERATE, channels=2, callback=callback) as stream:
        for line in sys.stdin:
            track_id = line.rstrip("\n")
            if track_id:
                out_file = f"{OUT_DIR}/{track_id}.m4a"
                if not Path(out_file).is_file():
                    try:
                        metadata = capture(chunks, stream, track_id, out_file)
                        annotate(metadata, out_file)
                    except:
                        Path(out_file).unlink(missing_ok=True)
                        raise


if __name__ == "__main__":
    main()
