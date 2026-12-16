from kb.chunker import chunk_note, split_sections
from kb.vault import Note


def make_note(body, tags=None):
    return Note(path="Тест/Нотатка.md", title="Нотатка", body=body, tags=tags or [])


def test_sections_follow_headings():
    body = "Вступ.\n\n# Назва\nПерший.\n\n## Підрозділ\nДругий.\n"
    assert split_sections(body) == [
        ("", "Вступ."),
        ("Назва", "Перший."),
        ("Назва > Підрозділ", "Другий."),
    ]


def test_hash_inside_code_block_is_not_a_heading():
    body = "# Заголовок\nТекст.\n```\n# коментар у коді\n```\n"
    sections = split_sections(body)
    assert len(sections) == 1 and "# коментар у коді" in sections[0][1]


def test_links_only_section_is_not_indexed():
    body = "# Тема\nЗмістовний текст.\n\n## Пов'язані нотатки\n- [[А]]\n- [[Б]]\n"
    chunks = chunk_note(make_note(body))
    assert [c.heading for c in chunks] == ["Тема"]


def test_long_section_is_split_on_paragraph_boundaries():
    paragraphs = ["а" * 400, "б" * 400, "в" * 400]
    chunks = chunk_note(make_note("# Довга\n" + "\n\n".join(paragraphs)), max_chars=500)
    assert len(chunks) == 3
    assert all(len(c.text) <= 500 for c in chunks)
    assert [c.ordinal for c in chunks] == [0, 1, 2]


def test_embed_text_has_context_and_no_wikilinks():
    chunk = chunk_note(make_note("# Тема\nДив. [[Інша|інша нотатка]].", tags=["індекси"]))[0]
    assert "Нотатка: Нотатка" in chunk.embed_text
    assert "Розділ: Тема" in chunk.embed_text
    assert "Теги: індекси" in chunk.embed_text
    assert "[[" not in chunk.embed_text and "інша нотатка" in chunk.embed_text
    assert "[[" in chunk.text
