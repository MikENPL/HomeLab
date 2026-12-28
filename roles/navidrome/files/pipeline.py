#!/usr/bin/env python3

import sys, os, getopt, subprocess, yt_dlp, re
from urllib.request import urlretrieve
from pathlib import Path
from enum import StrEnum, auto

class Mode(StrEnum):
    VIDEO = auto()
    PLAYLIST = auto()
    COVER = auto()
MUSIC_PATH = Path("/srv/music/")

def usage():
    print("""
    Usage:
    -h, --help: Print usage.

    -m, --mode: Select mode of operation, possible values: [video, playlist, cover]

    -l, --link <url>: Provide a link to a youtube channel to download it's cover image. [cover]

    -a, --artists <artists>: Set artists across an album. [playlist]

    -d, --directory <directory>: Set the directory to work on. [cover (optional), playlist]
    """)
def sanitize(value: str):
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', "_", value)
    return value.strip().rstrip(". ") or "_"


def quote(value: str):
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{value}"'

def video_pipeline():
    directories = Path(".").glob("*/unknown/")
    for directory in directories:
        artist = directory.parent.name

        subprocess.run([
            "kid3-cli",
            "-c", "select all",
            "-c", f"set album {quote(artist)}",
            "-c", f"set albumartist {quote(artist)}",
            "-c", "set picture ''",
            directory
        ], check=True)

def cover_pipeline(link: str, directory: Path | None = None):
    if "youtube" in link:
        youtube_cover_pipeline(link, directory)
        return
    if directory is None: sys.exit("Missing required argument: -d, --directory")

    urlretrieve(link, directory/"cover.jpg")

def youtube_cover_pipeline(link: str, directory:Path | None = None):
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(link, download=False, process=False)

    channel = info.get("channel") or info.get("title")
    if not channel:
        sys.exit("Could not determine channel name.")

    if directory is None:
        directory = Path(sanitize(channel)) / "unknown"

    avatar = next(
        (t["url"] for t in info.get("thumbnails", [])
         if t.get("id") == "avatar_uncropped"),
        None,
    )

    if not avatar:
        sys.exit(f"No avatar found for {channel}.")

    urlretrieve(avatar, directory / "cover.jpg")

def playlist_pipeline():
    pass


def main():
    mode = None
    link = None
    artists = None
    directory = None
    try:
        opts, args = getopt.gnu_getopt(
            sys.argv[1:],
            "hm:l:a:d:",
            ["help", "mode=", "link=", "artists=", "directory="]
        )
    except getopt.GetoptError as err:
        usage()
        sys.exit(1)


    for opt, value in opts:
        if opt in ("-h", "--help"):
            usage()
            sys.exit(0)
        elif opt in ("-m", "--mode"):
            try:
                mode = Mode(value)
            except ValueError:
                sys.exit(f"Invalid mode: {value}. Expected: {', '.join(Mode)}")
        elif opt in ("-l", "--link"):
            link = value
        elif opt in ("-d", "--directory"):
            directory = Path(value)
    if mode is None:
        sys.exit("Missing required argument: -m, --mode")

    match mode:
        case Mode.VIDEO:
            os.chdir(MUSIC_PATH)
            video_pipeline()
        case Mode.PLAYLIST:
            os.chdir(MUSIC_PATH/"Various Artists")
            playlist_pipeline()
        case Mode.COVER:
            if link is None: sys.exit("Missing required argument: -l, --link")
            os.chdir(MUSIC_PATH)
            cover_pipeline(link, directory)

if __name__ == "__main__":
    main()
