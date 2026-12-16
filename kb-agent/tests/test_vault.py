import pytest

from kb.vault import iter_notes, parse_note, resolve_note_path, strip_wikilinks

LIKE = "Індекси/Індекс і пошук LIKE.md"


def test_parse_note_reads_properties_tags_links(vault):
    note = parse_note(vault, vault / LIKE)
    assert note.path == LIKE
    assert note.title == "Індекс і пошук LIKE"
    assert "індекси" in note.tags
    assert note.links
    assert len(note.content_hash) == 64


def test_iter_notes_skips_service_folders(vault):
    before = [n.path for n in iter_notes(vault)]
    (vault / ".obsidian").mkdir()
    (vault / ".obsidian" / "x.md").write_text("x", encoding="utf-8")
    (vault / "_templates").mkdir()
    (vault / "_templates" / "t.md").write_text("t", encoding="utf-8")
    assert [n.path for n in iter_notes(vault)] == before


def test_resolve_note_path_blocks_escape(vault):
    for bad in ("../../etc/passwd", "/etc/passwd"):
        with pytest.raises(ValueError):
            resolve_note_path(vault, bad)
    with pytest.raises(FileNotFoundError):
        resolve_note_path(vault, "Неіснуюча")


def test_resolve_note_path_accepts_title_and_wikilink(vault):
    expected = (vault / LIKE).resolve()
    assert resolve_note_path(vault, "Індекс і пошук LIKE").resolve() == expected
    assert resolve_note_path(vault, "[[Індекс і пошук LIKE#Приклад]]").resolve() == expected


def test_strip_wikilinks():
    assert strip_wikilinks("[[A|b]] і [[C#D]] і [[E]]") == "b і C і E"
