from dotenv import load_dotenv
from mutagen.easymp4 import EasyMP4
from mutagen.mp4 import MP4, MP4Cover
import numpy as np
import requests
import sounddevice as sd

import json
import os
import socket
import subprocess
import time

load_dotenv()

HOSTNAME = socket.gethostname()
SOLOIST_API_KEY = os.getenv("SOLOIST_API_KEY")
WS = os.getenv("WS")

track_id = "2073QOEC8rBtSyTsRyaWiP"

chunks = []


def callback(indata, frames, time, status):
    chunks.append(indata.copy())


stream = sd.InputStream(samplerate=44100, channels=2, device="pulse", callback=callback)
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
time.sleep(1)  # Wait for player to start
ctl_now = subprocess.run(
    ["soloist", "ctl", "now", "--json"], text=True, capture_output=True
)
metadata = json.loads(ctl_now.stdout)["item"]["decorations"]
player.wait()

stream.stop()
stream.close()

audio = np.concatenate(chunks, axis=0)

ffmpeg_cmd = [
    "ffmpeg",
    "-y",
    "-f",
    "f32le",
    "-ar",
    "44100",
    "-ac",
    "2",
    "-i",
    "pipe:0",
    "-c:a",
    "aac",
    "-b:a",
    "256k",
    f"{track_id}.m4a",
]

ffmpeg = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
ffmpeg.communicate(input=audio.tobytes())
ffmpeg.wait()

m4a = EasyMP4(f"{track_id}.m4a")
m4a["title"] = metadata["identity"]["name"]
m4a["album"] = metadata["parent"]["entity"]["decorations"]["identity"]["name"]
m4a["artist"] = ", ".join(
    [c["entity"]["decorations"]["identity"]["name"] for c in metadata["creators"]]
)
m4a.save()

cover_url = next(
    (c["url"] for c in metadata["visual_identity"]["cover"] if c["size"] == "xlarge"),
    None,
)
r = requests.get(cover_url)
r.raise_for_status()
m4a = MP4(f"{track_id}.m4a")
m4a["covr"] = [MP4Cover(r.content, imageformat=MP4Cover.FORMAT_JPEG)]
m4a.save()
