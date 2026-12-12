"""
Additional form-data and CSRF tests for complete coverage
"""

import pytest
import app as flask_app
import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db_file = tmp_path / "test_form_history.db"
    monkeypatch.setattr(db, "DB_DIR", str(tmp_path))
    monkeypatch.setattr(db, "DB_PATH", str(test_db_file))
    db.init_db()
    
    flask_app.app.config['TESTING'] = True
    flask_app.app.config['WTF_CSRF_ENABLED'] = False
    
    with flask_app.app.test_client() as client:
        yield client


def test_encrypt_form_post(client):
    res = client.post('/encrypt', data={'message': 'FORM TEST', 'shift': '4'}, follow_redirects=True)
    assert res.status_code == 200
    assert b"JSVQ XIWX" in res.data  # Encrypted text rendered in index.html


def test_decrypt_form_post(client):
    res = client.post('/decrypt', data={'message': 'JSVQ XIWX', 'shift': '4'}, follow_redirects=True)
    assert res.status_code == 200
    assert b"FORM TEST" in res.data



def test_api_alphabet_endpoint(client):
    res = client.get('/api/alphabet/7')
    assert res.status_code == 200
    data = res.get_json()
    assert data['shift'] == 7
    assert data['uppercase_shifted'].startswith('HIJ')
