"""
Integration Tests for Flask Web Application Routes
"""

import json
import pytest
import app as flask_app
import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db_file = tmp_path / "test_app_history.db"
    monkeypatch.setattr(db, "DB_DIR", str(tmp_path))
    monkeypatch.setattr(db, "DB_PATH", str(test_db_file))
    db.init_db()
    
    flask_app.app.config['TESTING'] = True
    flask_app.app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for unit testing calls
    
    with flask_app.app.test_client() as client:
        yield client


def test_home_route(client):
    res = client.get('/')
    assert res.status_code == 200
    assert b"Caesar" in res.data
    assert b"Encrypt and Decrypt Your Message" in res.data




def test_encrypt_api(client):
    payload = {'message': 'HELLO WORLD', 'shift': 3}
    res = client.post('/encrypt', data=json.dumps(payload), content_type='application/json')
    assert res.status_code == 200
    data = res.get_json()
    assert data['success'] is True
    assert data['result_message'] == 'KHOOR ZRUOG'
    assert data['shift'] == 3


def test_decrypt_api(client):
    payload = {'message': 'KHOOR ZRUOG', 'shift': 3}
    res = client.post('/decrypt', data=json.dumps(payload), content_type='application/json')
    assert res.status_code == 200
    data = res.get_json()
    assert data['success'] is True
    assert data['result_message'] == 'HELLO WORLD'


def test_encrypt_validation_errors(client):
    # Empty message
    res = client.post('/encrypt', data=json.dumps({'message': '', 'shift': 3}), content_type='application/json')
    assert res.status_code == 400
    
    # Invalid shift
    res = client.post('/encrypt', data=json.dumps({'message': 'Hello', 'shift': 99}), content_type='application/json')
    assert res.status_code == 400


def test_bruteforce_api(client):
    payload = {'ciphertext': 'KHOOR ZRUOG', 'known_plaintext': 'HELLO WORLD'}
    res = client.post('/bruteforce', data=json.dumps(payload), content_type='application/json')
    assert res.status_code == 200
    data = res.get_json()
    assert data['success'] is True
    assert len(data['results']) == 25
    # Verify key 3 matches known plaintext
    match = [r for r in data['results'] if r['is_match']]
    assert len(match) == 1
    assert match[0]['key'] == 3


def test_history_api_actions(client):
    # Add an entry first
    client.post('/encrypt', data=json.dumps({'message': 'TEST', 'shift': 5}), content_type='application/json')
    records = db.get_history_records()
    assert len(records) >= 1
    record_id = records[0]['id']
    
    # Delete single
    del_res = client.post(f'/history/delete/{record_id}', content_type='application/json')
    assert del_res.status_code == 200
    
    # Add another and clear
    client.post('/encrypt', data=json.dumps({'message': 'TEST 2', 'shift': 2}), content_type='application/json')
    clear_res = client.post('/history/clear', content_type='application/json')
    assert clear_res.status_code == 200
    assert len(db.get_history_records()) == 0


def test_health_endpoint(client):
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json() == {'status': 'ok'}
