"""Find albums and tracks in the music folders."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

AUDIO_EXTS = {".mp3", ".ogg", ".flac", ".wav"}
COVER_STEMS = ("cover", "folder", "front", "album")
IMAGE_EXTS = (".jpg", ".jpeg", ".png")
PLAYLIST_EXTS = (".m3u", ".m3u8")
LOOSE_ALBUM_NAME = "Songs"

_TRACK_PREFIX = re.compile(r"^(?:\d{1,3}\s*[-._)]\s*|\d{2,3}\s+)")


def natural_key(s: str) -> list[int | str]:
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def track_title(path: str) -> str:
    stem = Path(path).stem
    title = _TRACK_PREFIX.sub("", stem).replace("_", " ").strip()
    return title or stem


@dataclass
class Album:
    name: str
    path: str
    tracks: list[str] = field(default_factory=list)
    cover: str | None = None
    playlist: bool = False  # made from an .m3u file, not a folder


def _audio_files(folder: str, names: list[str]) -> list[str]:
    files = [
        n for n in names if not n.startswith(".") and os.path.splitext(n)[1].lower() in AUDIO_EXTS
    ]
    return [os.path.join(folder, n) for n in sorted(files, key=natural_key)]


def _find_cover(folder: str, names: list[str]) -> str | None:
    lower = {n.lower(): n for n in names}
    for stem in COVER_STEMS:
        for ext in IMAGE_EXTS:
            if stem + ext in lower:
                return os.path.join(folder, lower[stem + ext])
    return None


def read_playlist(path: str) -> list[str]:
    """Songs listed in an .m3u/.m3u8 file (paths relative to the file are fine).
    Songs that don't exist are skipped."""
    folder = os.path.dirname(path)
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return []
    tracks = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        track = os.path.normpath(os.path.join(folder, line.replace("\\", "/")))
        if os.path.splitext(track)[1].lower() in AUDIO_EXTS and os.path.isfile(track):
            tracks.append(track)
    return tracks


def _playlists(folder: str, names: list[str]) -> list[Album]:
    out = []
    for n in names:
        stem, ext = os.path.splitext(n)
        if n.startswith(".") or ext.lower() not in PLAYLIST_EXTS:
            continue
        path = os.path.join(folder, n)
        tracks = read_playlist(path)
        if tracks:
            cover = next(
                (os.path.join(folder, stem + e) for e in IMAGE_EXTS if stem + e in names), None
            )
            out.append(Album(stem, path, tracks, cover, playlist=True))
    return out


def scan(music_dirs: list[str]) -> list[Album]:
    """Every folder holding audio files becomes one album, and every .m3u file
    one playlist; sorted by name."""
    albums: list[Album] = []
    for root in music_dirs:
        if not os.path.isdir(root):
            continue
        for folder, dirs, names in os.walk(root, followlinks=True):
            dirs[:] = sorted((d for d in dirs if not d.startswith(".")), key=natural_key)
            albums += _playlists(folder, names)
            tracks = _audio_files(folder, names)
            if not tracks:
                continue
            same = os.path.normpath(folder) == os.path.normpath(root)
            name = LOOSE_ALBUM_NAME if same else os.path.basename(folder)
            albums.append(Album(name, folder, tracks, _find_cover(folder, names)))
    albums.sort(key=lambda a: natural_key(a.name))
    return albums


def signature(music_dirs: list[str]) -> frozenset[tuple[str, int, int]]:
    """Cheap fingerprint of the music folders: every audio and cover file's
    path, size and modification time. Changes while a copy is still running."""
    sig: set[tuple[str, int, int]] = set()
    for root in music_dirs:
        if not os.path.isdir(root):
            continue
        for folder, dirs, names in os.walk(root, followlinks=True):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for n in names:
                ext = os.path.splitext(n)[1].lower()
                if n.startswith(".") or (
                    ext not in AUDIO_EXTS and ext not in IMAGE_EXTS and ext not in PLAYLIST_EXTS
                ):
                    continue
                path = os.path.join(folder, n)
                try:
                    st = os.stat(path)
                except OSError:
                    continue
                sig.add((path, st.st_size, st.st_mtime_ns))
    return frozenset(sig)


def embedded_cover(track: str) -> bytes | None:
    """Album art stored inside the audio file, if any."""
    try:
        import mutagen
    except ImportError:
        return None
    try:
        f = mutagen.File(track)  # type: ignore[attr-defined]
    except Exception:
        return None
    if f is None:
        return None
    pictures = getattr(f, "pictures", None)  # FLAC
    if pictures:
        return pictures[0].data
    tags = getattr(f, "tags", None)
    if tags is None:
        return None
    if hasattr(tags, "getall"):  # ID3 (MP3)
        apic = tags.getall("APIC")
        if apic:
            return apic[0].data
    return None


def track_length(track: str) -> float | None:
    try:
        import mutagen

        f = mutagen.File(track)  # type: ignore[attr-defined]
        return float(f.info.length) if f is not None else None
    except Exception:
        return None
