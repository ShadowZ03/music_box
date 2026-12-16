from musicbox import library


def touch(p):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"")


def test_scan_albums_and_loose_songs(tmp_path):
    touch(tmp_path / "loose.mp3")
    touch(tmp_path / "Zoo Songs" / "10 - Ten.mp3")
    touch(tmp_path / "Zoo Songs" / "2 - Two.mp3")
    touch(tmp_path / "Zoo Songs" / "cover.JPG")
    touch(tmp_path / "Zoo Songs" / "notes.txt")
    touch(tmp_path / "Artist" / "Album A" / "a.ogg")
    touch(tmp_path / ".hidden" / "x.mp3")

    albums = library.scan([str(tmp_path), str(tmp_path / "missing")])
    names = [a.name for a in albums]
    assert names == ["Album A", "Songs", "Zoo Songs"]
    zoo = albums[2]
    assert [library.track_title(t) for t in zoo.tracks] == ["Two", "Ten"]  # natural order
    assert zoo.cover and zoo.cover.endswith("cover.JPG")
    assert albums[0].cover is None


def test_track_title():
    assert library.track_title("/m/01. Hello World.mp3") == "Hello World"
    assert library.track_title("/m/03_Baby_Shark.mp3") == "Baby Shark"
    assert library.track_title("/m/1999.mp3") == "1999"
    assert library.track_title("/m/7 Rings.mp3") == "7 Rings"
    assert library.track_title("/m/05 Intro.mp3") == "Intro"


def test_signature_sees_new_and_growing_files(tmp_path):
    touch(tmp_path / "A" / "1.mp3")
    touch(tmp_path / "A" / "notes.txt")
    first = library.signature([str(tmp_path)])
    assert first == library.signature([str(tmp_path)])

    (tmp_path / "A" / "notes.txt").write_text("ignored")
    assert library.signature([str(tmp_path)]) == first

    touch(tmp_path / "B" / "1.mp3")
    second = library.signature([str(tmp_path)])
    assert second != first

    (tmp_path / "B" / "1.mp3").write_bytes(b"more data")  # a copy still running
    assert library.signature([str(tmp_path)]) != second
    assert library.signature([str(tmp_path / "missing")]) == frozenset()


def test_m3u_playlists(tmp_path):
    touch(tmp_path / "Bedtime" / "01 - Moon.mp3")
    touch(tmp_path / "Dance" / "Jump.ogg")
    (tmp_path / "Favourites.m3u").write_text(
        "#EXTM3U\n# comment\nDance/Jump.ogg\nBedtime\\01 - Moon.mp3\nmissing.mp3\n"
    )
    touch(tmp_path / "Favourites.png")
    (tmp_path / "Empty.m3u8").write_text("nothing.mp3\n")

    albums = library.scan([str(tmp_path)])
    assert [a.name for a in albums] == ["Bedtime", "Dance", "Favourites"]
    fav = albums[2]
    assert fav.playlist and fav.cover and fav.cover.endswith("Favourites.png")
    assert [library.track_title(t) for t in fav.tracks] == ["Jump", "Moon"]
