import hashlib
import hmac
import json
import random
import sys
import time
from urllib.parse import urlencode
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import sympy as sp
from fastapi.testclient import TestClient

import main
from math_engine import DIFFICULTIES, TOPICS, X, is_correct, make_task, parse_answer


def test_math_generation_and_equivalent_answers():
    random.seed(30)
    for topic in TOPICS:
        for difficulty in DIFFICULTIES:
            for _ in range(32):
                task = make_task(topic, difficulty)
                got = parse_answer(sp.sstr(task.answer))
                assert is_correct(topic, task.answer, got), (topic, difficulty, task.answer)
                assert len(task.graph['x']) > 100
                assert any(y is not None for y in task.graph['y'])


def test_integrals_are_equivalent_up_to_constant():
    t = make_task('integral', 'easy')
    assert is_correct('integral', t.answer, t.answer + 17)
    assert not is_correct('integral', t.answer, t.answer + X)


def test_parser_rejects_code():
    with pytest.raises(ValueError):
        parse_answer('__import__("os").system("whoami")')
    with pytest.raises(ValueError):
        parse_answer('2**1000000')


def test_signed_definite_area_value():
    for _ in range(50):
        task = make_task('definite', 'hard')
        g = task.graph
        assert g['a'] < g['b']
        assert task.answer.is_real


def test_valid_and_invalid_init_data(monkeypatch):
    monkeypatch.setattr(main, 'DEMO_MODE', False)
    monkeypatch.setattr(main, 'BOT_TOKEN', '123:TEST_TOKEN')
    fields = {'auth_date': str(int(time.time())),
              'user': json.dumps({'id': 1001, 'first_name': 'Test'}, separators=(',', ':'))}
    check = '\n'.join(f'{k}={v}' for k, v in sorted(fields.items()))
    secret = hmac.new(b'WebAppData', main.BOT_TOKEN.encode(), hashlib.sha256).digest()
    digest = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    good = urlencode({**fields, 'hash': digest})
    assert main.validate_init_data(good)[0] == 1001
    with pytest.raises(Exception):
        main.validate_init_data(good.replace('1001', '9999'))
    with pytest.raises(Exception):
        main.validate_init_data('')


def test_full_api_flow_in_local_demo(tmp_path, monkeypatch):
    monkeypatch.setattr(main, 'DB_PATH', tmp_path / 'demo.sqlite3')
    monkeypatch.setattr(main, 'DEMO_MODE', True)
    monkeypatch.setattr(main, 'APP_URL', '')
    main.setup_db()
    with TestClient(main.app) as client:
        initial = client.post('/api/profile', json={}).json()
        assert initial['xp'] == 0
        task_response = client.post('/api/task', json={'topic': 'derivative', 'difficulty': 'easy'})
        assert task_response.status_code == 200
        task = task_response.json()
        assert 'answer' not in task
        hinted = client.post('/api/hint', json={'task_id': task['task_id']})
        assert hinted.status_code == 200
        with main.db() as con:
            row = con.execute('SELECT expected FROM tasks WHERE task_id=?', (task['task_id'],)).fetchone()
        submitted = client.post('/api/check', json={'task_id': task['task_id'], 'answer': row['expected']})
        assert submitted.status_code == 200
        result = submitted.json()
        assert result['correct']
        assert result['xp_gained'] == 5
        assert result['profile']['xp'] == 5
        duplicate = client.post('/api/check', json={'task_id': task['task_id'], 'answer': row['expected']})
        assert duplicate.status_code == 409
        leader = client.post('/api/leaderboard', json={})
        assert leader.json()['leaders'][0]['xp'] == 5
        assert client.get('/').status_code == 200
        assert client.get('/health').json()['ok'] is True
