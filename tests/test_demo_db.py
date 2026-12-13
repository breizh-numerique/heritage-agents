import importlib.util
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "examples" / "data"
spec = importlib.util.spec_from_file_location(
    "build_demo_db", DATA_DIR / "build_demo_db.py"
)
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def load_deeds() -> list[dict]:
    return json.loads((DATA_DIR / "deeds.json").read_text(encoding="utf-8"))


def test_build_populates_external_content_search(tmp_path: Path) -> None:
    path = tmp_path / "demo.db"
    module.build(path)

    with sqlite3.connect(path) as connection:
        columns = [row[1] for row in connection.execute("PRAGMA table_info(deeds)")]
        assert columns == ["id", "year", "kind", "parish", "place", "parties", "text"]
        for query in ("text:maison", "parties:Dorval", "place:Brumes"):
            matches = connection.execute(
                """
                SELECT deeds.id FROM deeds_fts
                JOIN deeds ON deeds.id = deeds_fts.rowid
                WHERE deeds_fts MATCH ?
                """,
                (query,),
            ).fetchall()
            assert matches
        assert connection.execute("SELECT count(*) FROM deeds").fetchone() == (
            len(load_deeds()),
        )
        connection.execute(
            "INSERT INTO deeds_fts(deeds_fts, rank) VALUES('integrity-check', 1)"
        )


def test_build_replaces_existing_tables_and_search_index(tmp_path: Path) -> None:
    path = tmp_path / "demo.db"
    module.build(path)
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE unrelated (value TEXT)")
        connection.execute("INSERT INTO unrelated VALUES ('preserved')")
        connection.execute("UPDATE deeds SET text = 'ancien contenu'")
        connection.execute("INSERT INTO deeds_fts(deeds_fts) VALUES('rebuild')")

    module.build(path)

    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT value FROM unrelated").fetchall() == [
            ("preserved",)
        ]
        assert connection.execute(
            "SELECT count(*) FROM deeds_fts WHERE deeds_fts MATCH 'ancien'"
        ).fetchone() == (0,)
        assert (
            connection.execute(
                "SELECT count(*) FROM deeds_fts WHERE deeds_fts MATCH 'maison'"
            ).fetchone()[0]
            > 0
        )
        assert connection.execute("SELECT count(*) FROM deeds").fetchone() == (
            len(load_deeds()),
        )


def test_default_database_is_next_to_script(tmp_path: Path) -> None:
    script_dir = tmp_path / "scripts"
    script_dir.mkdir()
    for name in ("build_demo_db.py", "deeds.json"):
        shutil.copy(DATA_DIR / name, script_dir / name)
    subprocess.run(
        [sys.executable, str(script_dir / "build_demo_db.py")],
        cwd=tmp_path,
        check=True,
    )
    assert (script_dir / "demo.db").is_file()
    assert not (tmp_path / "demo.db").exists()


def test_fictional_corpus_shape() -> None:
    deeds = load_deeds()
    assert len(deeds) == 20
    assert all(1600 <= deed["year"] <= 1789 for deed in deeds)
    assert len({deed["parish"] for deed in deeds}) == 3
    assert all(
        4 <= len(re.findall(r"[.!?](?:\s|$)", deed["text"])) <= 6 for deed in deeds
    )
    assert all(
        sum(other["place"] == deed["place"] for other in deeds) > 1 for deed in deeds
    )
    for family in ("Dorval", "Valec", "Merrin"):
        assert len({deed["parish"] for deed in deeds if family in deed["parties"]}) > 1
