import base64
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler
import os
from pathlib import Path
import re
import socket
import socketserver
import subprocess
import sys
from urllib.parse import urlparse, parse_qs, quote


from dotenv import load_dotenv
from mutagen.easymp4 import EasyMP4
from mutagen.mp4 import MP4, MP4Cover
import numpy as np
import requests
import sounddevice as sd

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
PORT = int(os.getenv("PORT"))
SOLOIST_API_KEY = os.getenv("SOLOIST_API_KEY")

OUT_DIR = sys.argv[1]
HOSTNAME = socket.gethostname()

SAMPLERATE = 48000
REDIRECT_URI = f"http://127.0.0.1:{PORT}/callback.html"

executor = ThreadPoolExecutor(max_workers=1)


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
        ]
    )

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


def annotate(track, out_file):
    easy_mp4 = EasyMP4(out_file)
    easy_mp4["title"] = track["name"]
    easy_mp4["album"] = track["album"]["name"]
    easy_mp4["artist"] = ", ".join([a["name"] for a in track["artists"]])
    easy_mp4.save()

    biggest_cover = max(track["album"]["images"], key=lambda i: i["width"])
    r = requests.get(biggest_cover["url"])
    r.raise_for_status()
    mp4 = MP4(out_file)
    mp4["covr"] = [MP4Cover(r.content, imageformat=MP4Cover.FORMAT_JPEG)]
    mp4.save()


def clean(s):
    s = re.sub(r" - .*$", "", s)  # e.g. " - Remastered ..."
    s = re.sub(r" \(.*$", "", s)  # e.g. " (feat. ...)"
    s = re.sub(r"[^\w]+", "_", s)
    s = re.sub(r"^_", "", s)
    s = re.sub(r"_$", "", s)
    return s


def name_file(track):
    return " ".join(
        [clean(track["artists"][0]["name"]), clean(track["name"]), track["id"]]
    )


def download(tracks):
    chunks = []

    def callback(indata, frames, time, status):
        chunks.append(indata.copy())

    with sd.InputStream(samplerate=SAMPLERATE, channels=2, callback=callback) as stream:
        for track in tracks:
            out_file = f"{OUT_DIR}/{name_file(track)}.m4a"
            out_path = Path(out_file)
            if not out_path.is_file():
                try:
                    capture(chunks, stream, track["id"], out_file)
                    annotate(track, out_file)
                except:
                    out_path.unlink(missing_ok=True)
                    raise


def get_access_token(code):
    basic = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={
            "Authorization": f"Basic {basic}",
        },
        data={
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "grant_type": "authorization_code",
        },
    )
    r.raise_for_status()

    return r.json()["access_token"]


def get_tracks(access_token):
    tracks = []
    next = "https://api.spotify.com/v1/me/tracks?limit=50"
    while next:
        r = requests.get(
            next,
            headers={
                "Authorization": f"Bearer {access_token}",
            },
        )
        r.raise_for_status()
        json = r.json()
        tracks.extend([i["track"] for i in json["items"]])
        next = json["next"]

    return tracks


class HTTPRequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        url = urlparse(self.path)

        if url.path == "/":
            self.send_response(302)
            self.send_header(
                "Location",
                f"https://accounts.spotify.com/authorize?response_type=code&client_id={CLIENT_ID}&scope=user-library-read&redirect_uri={quote(REDIRECT_URI)}",
            )
            self.end_headers()
            return

        if url.path == "/callback.html":
            try:
                qs = parse_qs(url.query)
                access_token = get_access_token(qs["code"][0])
                tracks = get_tracks(access_token)
                executor.submit(download, tracks)
                self.send_response(202)
                self.end_headers()
            except:
                self.send_response(400)
                self.end_headers()
            finally:
                return

        self.send_response(404)
        self.end_headers()


def main():
    with socketserver.ThreadingTCPServer(("", PORT), HTTPRequestHandler) as httpd:
        print(f"Visit http://127.0.0.1:{PORT}/")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
