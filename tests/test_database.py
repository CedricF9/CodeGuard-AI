
from database import history


def test_database_creation(tmp_path, monkeypatch):

    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(history, "DB_NAME", test_db)

    history.initialize_database()

    assert test_db.exists()


def test_save_analysis(tmp_path, monkeypatch):

    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(history, "DB_NAME", test_db)

    history.initialize_database()

    results = {
        "success": True,
        "findings": [],
        "error": None
    }

    history.save_analysis(
        "print('Hello')",
        "Static Analysis",
        results
    )

    records = history.get_history()

    assert len(records) == 1
    assert records[0]["analysis_mode"] == "Static Analysis"
    assert records[0]["status"] == "Completed"


def test_delete_analysis(tmp_path, monkeypatch):

    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(history, "DB_NAME", test_db)

    history.initialize_database()

    history.save_analysis(
        "print('Hello')",
        "AI Analysis",
        {
            "success": True,
            "findings": [],
            "error": None
        }
    )

    records = history.get_history()

    history.delete_analysis(records[0]["id"])

    assert len(history.get_history()) == 0
