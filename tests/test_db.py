"""
Unit Tests for Database Operations
"""

import os
import pytest
import db


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    test_db_file = tmp_path / "test_history.db"
    monkeypatch.setattr(db, "DB_DIR", str(tmp_path))
    monkeypatch.setattr(db, "DB_PATH", str(test_db_file))
    db.init_db()
    yield


def test_add_and_retrieve_history():
    row_id = db.add_history_entry("HELLO WORLD", "KHOOR ZRUOG", "encrypt", 3)
    assert row_id > 0
    
    records = db.get_history_records()
    assert len(records) == 1
    assert records[0]["original_message"] == "HELLO WORLD"
    assert records[0]["result_message"] == "KHOOR ZRUOG"
    assert records[0]["operation_type"] == "encrypt"
    assert records[0]["shift_key"] == 3


def test_filter_and_search():
    db.add_history_entry("SECRET ALPHA", "VHFUHW DOSKD", "encrypt", 3)
    db.add_history_entry("VHFUHW DOSKD", "SECRET ALPHA", "decrypt", 3)
    db.add_history_entry("BANANA", "EDQDQD", "encrypt", 3)
    
    # Filter by encrypt
    encrypt_records = db.get_history_records(filter_type="encrypt")
    assert len(encrypt_records) == 2
    
    # Filter by decrypt
    decrypt_records = db.get_history_records(filter_type="decrypt")
    assert len(decrypt_records) == 1
    
    # Search for BANANA
    search_results = db.get_history_records(search_query="BANANA")
    assert len(search_results) == 1
    assert search_results[0]["original_message"] == "BANANA"


def test_delete_and_clear():
    id1 = db.add_history_entry("MSG 1", "RES 1", "encrypt", 1)
    id2 = db.add_history_entry("MSG 2", "RES 2", "decrypt", 2)
    
    assert db.delete_history_entry(id1) is True
    records = db.get_history_records()
    assert len(records) == 1
    assert records[0]["id"] == id2
    
    # Clear all
    cleared = db.clear_all_history()
    assert cleared == 1
    assert len(db.get_history_records()) == 0
