import chromadb
import pytest

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import EmbedderMismatch, KnowledgeStore
from kb.vault import iter_notes


def test_index_then_search(vault, store):
    total = len(list(iter_notes(vault)))
    report = index_vault(vault, store)
    assert report.added == total and store.count() == report.chunks
    hits = store.search("Звичайний індекс B-дерево пошук LIKE шаблон", k=3)
    assert "Індекси/Індекс і пошук LIKE.md" in [h.path for h in hits]


def test_incremental_reindex(vault, store):
    total = len(list(iter_notes(vault)))
    index_vault(vault, store)
    assert index_vault(vault, store).unchanged == total
    changed = vault / "Індекси" / "Триграмний індекс.md"
    changed.write_text(changed.read_text(encoding="utf-8") + "\nНовий абзац.\n", encoding="utf-8")
    (vault / "Нормалізація" / "Перша нормальна форма.md").unlink()
    report = index_vault(vault, store)
    assert (report.updated, report.deleted, report.unchanged) == (1, 1, total - 2)
    assert "Нормалізація/Перша нормальна форма.md" not in store.indexed_hashes()


def test_tag_filter(vault, store):
    index_vault(vault, store)
    hits = store.search("рядки", k=5, tag="транзакції")
    assert hits and all(h.path.startswith("Транзакції й ізоляція/") for h in hits)


def test_embedder_mismatch_is_detected(tmp_path):
    client = chromadb.PersistentClient(path=str(tmp_path / "db"))
    KnowledgeStore(HashEmbedder(dim=256), "kb_one", client=client)
    with pytest.raises(EmbedderMismatch):
        KnowledgeStore(HashEmbedder(dim=128), "kb_one", client=client)
