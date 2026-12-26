#!/usr/bin/env python3

import sys, os, getopt, subprocess
import youtube
from pathlib import Path
from enum import StrEnum, auto

class Mode(StrEnum):
    VIDEO = auto()
    PLAYLIST = auto()
MUSIC_PATH = Path("/srv/music/")

def usage():
    print("""
    Usage:
    -h, --help: Print usage.

    -m, --mode: Select mode of operation, possible values: [video, playlist]
    """)
def quote(value:str):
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
            #"-c", "set picture ''",
            directory
        ], check=True)


def playlist_pipeline():
    pass
def main():
    mode = None
    try:
        opts, args = getopt.gnu_getopt(
            sys.argv[1:],
            "hm:",
            ["help", "mode="]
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
    if mode is None:
        sys.exit("Missing required argument: -m, --mode")

    match mode:
        case Mode.VIDEO:
            os.chdir(MUSIC_PATH)
            video_pipeline()
        case Mode.PLAYLIST:
            os.chdir(MUSIC_PATH/"Various Artists")
            playlist_pipeline()

if __name__ == "__main__":
    main()
