import random
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sympy as sp
from fastapi.testclient import TestClient
import main
from math_engine import TOPICS, DIFFICULTIES, X, make_task, parse_answer, is_correct


def test_every_generated_solution_has_steps_and_graph_data():
    random.seed(42)
    seen_parts = False
    for topic in TOPICS:
        for diff in DIFFICULTIES:
            for _ in range(100):
                task = make_task(topic,diff)
                assert len(task.steps) >= 3
                assert all(set(step) == {'title','latex','note'} and step['latex'] for step in task.steps)
                assert is_correct(topic, task.answer, parse_answer(sp.sstr(task.answer)))
                if topic == 'definite':
                    g=task.graph
                    assert len(g['area_x']) == len(g['area_y']) == len(g['accumulated'])
                    assert abs(g['accumulated'][0]) < 1e-7
                    assert abs(g['accumulated'][-1] - float(task.answer)) < 1e-4
                if topic == 'limit':
                    assert task.graph['limit'] is not None
                    assert abs(task.graph['limit'] - float(task.answer)) < 1e-5
                if topic == 'integral' and diff == 'hard':
                    seen_parts |= 'по частям' in str(task.steps)
    assert seen_parts


def test_daily_task_is_stable_and_bonus_only_once(tmp_path,monkeypatch):
    monkeypatch.setattr(main,'DB_PATH',tmp_path/'daily.sqlite3')
    monkeypatch.setattr(main,'DEMO_MODE',True)
    monkeypatch.setattr(main,'APP_URL','')
    monkeypatch.setattr(main,'USE_POSTGRES',False)
    main.setup_db()
    with TestClient(main.app) as client:
        d1=client.post('/api/daily',json={})
        assert d1.status_code==200,d1.text
        task=d1.json()['task']
        assert task['daily'] and 'answer_latex' not in task
        assert client.post('/api/daily',json={}).json()['task']['task_id']==task['task_id']
        with main.db() as con:
            answer=con.execute('SELECT expected FROM tasks WHERE task_id=?',(task['task_id'],)).fetchone()['expected']
        result=client.post('/api/check',json={'task_id':task['task_id'],'answer':answer})
        assert result.status_code==200,result.text
        assert result.json()['xp_gained']>=30
        assert len(result.json()['steps'])>=3
        assert result.json()['profile']['daily_solved']==1
        again=client.post('/api/daily',json={}).json()['task']
        assert again['completed'] and again['correct']
        assert 'steps' in again and 'answer_latex' in again
        assert client.post('/api/check',json={'task_id':task['task_id'],'answer':answer}).status_code==409


def test_achievements_unlock_and_answer_C_accepted(tmp_path,monkeypatch):
    monkeypatch.setattr(main,'DB_PATH',tmp_path/'achievement.sqlite3')
    monkeypatch.setattr(main,'DEMO_MODE',True)
    monkeypatch.setattr(main,'APP_URL','')
    monkeypatch.setattr(main,'USE_POSTGRES',False)
    main.setup_db()
    with TestClient(main.app) as client:
        task=client.post('/api/task',json={'topic':'integral','difficulty':'easy'}).json()
        with main.db() as con:
            answer=con.execute('SELECT expected FROM tasks WHERE task_id=?',(task['task_id'],)).fetchone()['expected']
        result=client.post('/api/check',json={'task_id':task['task_id'],'answer':answer+'+C'}).json()
        assert result['correct']
        assert next(x for x in result['profile']['achievements'] if x['id']=='first')['unlocked']
        assert not next(x for x in result['profile']['achievements'] if x['id']=='ten')['unlocked']
