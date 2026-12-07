"""Math Quest РХТУ: FastAPI backend + Telegram Web App.

Запуск: uvicorn main:app --host 0.0.0.0 --port 8000
На Render: uvicorn main:app --host 0.0.0.0 --port $PORT
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import sqlite3
import time
from datetime import datetime, timezone
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from urllib.parse import parse_qsl

import httpx
import sympy as sp
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from math_engine import DIFFICULTIES, TOPICS, is_correct, make_task, parse_answer
from rhtu_course import SECTIONS, VARIANTS, make_course_task

logging.basicConfig(level=logging.INFO)
log = logging.getLogger('math-quest')
BASE = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv('DB_PATH', str(BASE / 'math_quest.sqlite3')))
DATABASE_URL = os.getenv('DATABASE_URL', '').strip()
USE_POSTGRES = bool(DATABASE_URL)
BOT_TOKEN = os.getenv('BOT_TOKEN', '').strip()
APP_URL = (os.getenv('APP_URL') or os.getenv('RENDER_EXTERNAL_URL') or '').rstrip('/')
DEMO_MODE = os.getenv('DEMO_MODE', '0') == '1'
FEEDBACK_FORM_ID = os.getenv('FEEDBACK_FORM_ID', '').strip()
FEEDBACK_COOLDOWN = 120
WEBHOOK_SECRET = hashlib.sha256(('webhook:' + BOT_TOKEN).encode()).hexdigest() if BOT_TOKEN else ''


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_db()
    if BOT_TOKEN and APP_URL.startswith('https://'):
        # HTTPS + webhook позволяют одновременно держать сайт и Telegram-бота в одном веб-сервисе.
        async with httpx.AsyncClient(timeout=12) as client:
            for method, payload in (
                ('setWebhook', {'url': APP_URL + '/telegram',
                                'secret_token': WEBHOOK_SECRET,
                                'drop_pending_updates': True}),
                ('setChatMenuButton', {'menu_button': {'type': 'web_app',
                                                      'text': '📚 Учиться',
                                                      'web_app': {'url': APP_URL}}}),
            ):
                try:
                    resp = await client.post(f'https://api.telegram.org/bot{BOT_TOKEN}/{method}', json=payload)
                    resp.raise_for_status()
                    if not resp.json().get('ok'):
                        log.warning('%s: Telegram сообщил об ошибке: %s', method, resp.text[:300])
                    else:
                        log.info('%s: успешно', method)
                except (httpx.HTTPError, ValueError) as exc:
                    log.warning('Не удалось выполнить %s (%s)', method, type(exc).__name__)
    else:
        log.warning('Telegram webhook не настроен. Для Render проверь BOT_TOKEN и APP_URL/RENDER_EXTERNAL_URL.')
    yield


app = FastAPI(title='Math Quest Mini App', lifespan=lifespan)
app.mount('/static', StaticFiles(directory=str(BASE / 'static')), name='static')


class DbConnection:
    """Один интерфейс для SQLite и PostgreSQL (плейсхолдеры ?)."""
    def __init__(self, raw, postgres: bool):
        self.raw, self.postgres = raw, postgres

    def execute(self, sql: str, params=()):
        if self.postgres:
            if sql.strip().upper() == 'BEGIN IMMEDIATE':
                # psycopg начинает транзакцию автоматически.
                return None
            sql = sql.replace('?', '%s')
        return self.raw.execute(sql, params)


@contextmanager
def db():
    if USE_POSTGRES:
        import psycopg
        from psycopg.rows import dict_row
        raw = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=15)
    else:
        raw = sqlite3.connect(DB_PATH, timeout=20)
        raw.row_factory = sqlite3.Row
    try:
        yield DbConnection(raw, USE_POSTGRES)
        raw.commit()
    except Exception:
        raw.rollback()
        raise
    finally:
        raw.close()


def setup_db():
    if not USE_POSTGRES:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    id_type = 'BIGINT' if USE_POSTGRES else 'INTEGER'
    with db() as con:
        con.execute(f'''CREATE TABLE IF NOT EXISTS players (
            user_id {id_type} PRIMARY KEY, nickname TEXT NOT NULL,
            xp INTEGER NOT NULL DEFAULT 0,
            solved INTEGER NOT NULL DEFAULT 0,
            mistakes INTEGER NOT NULL DEFAULT 0,
            streak INTEGER NOT NULL DEFAULT 0,
            best_streak INTEGER NOT NULL DEFAULT 0
        )''')
        con.execute(f'''CREATE TABLE IF NOT EXISTS tasks (
            task_id TEXT PRIMARY KEY,
            user_id {id_type} NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            question_latex TEXT NOT NULL,
            expected TEXT NOT NULL,
            answer_latex TEXT NOT NULL,
            hint TEXT NOT NULL,
            explanation TEXT NOT NULL,
            graph TEXT NOT NULL,
            steps TEXT NOT NULL DEFAULT '[]',
            daily_key TEXT NOT NULL DEFAULT '',
            correct INTEGER NOT NULL DEFAULT 0,
            used_hint INTEGER NOT NULL DEFAULT 0,
            mistaken INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0,
            created_at INTEGER NOT NULL
        )''')
        con.execute(f'''CREATE TABLE IF NOT EXISTS daily_assignments (
            user_id {id_type} NOT NULL,
            day TEXT NOT NULL,
            task_id TEXT NOT NULL,
            PRIMARY KEY (user_id, day)
        )''')
        con.execute(f'''CREATE TABLE IF NOT EXISTS feedback_limits (
            user_id {id_type} PRIMARY KEY,
            last_attempt INTEGER NOT NULL
        )''')
        con.execute('CREATE INDEX IF NOT EXISTS idx_tasks_user ON tasks(user_id, created_at)')
        # Миграция предыдущей локальной версии, где ещё не было решений и ежедневных задач.
        if USE_POSTGRES:
            for name, definition in (
                ('steps', "TEXT NOT NULL DEFAULT '[]'"),
                ('daily_key', "TEXT NOT NULL DEFAULT ''"),
                ('correct', 'INTEGER NOT NULL DEFAULT 0'),
            ):
                con.execute(f'ALTER TABLE tasks ADD COLUMN IF NOT EXISTS {name} {definition}')
        else:
            columns = {row['name'] for row in con.execute('PRAGMA table_info(tasks)').fetchall()}
            for name, definition in (
                ('steps', "TEXT NOT NULL DEFAULT '[]'"),
                ('daily_key', "TEXT NOT NULL DEFAULT ''"),
                ('correct', 'INTEGER NOT NULL DEFAULT 0'),
            ):
                if name not in columns:
                    con.execute(f'ALTER TABLE tasks ADD COLUMN {name} {definition}')


ACHIEVEMENTS = [
    {'id':'first', 'emoji':'🌱', 'title':'Первое решение', 'description':'Реши первую задачу', 'metric':'solved', 'goal':1},
    {'id':'ten', 'emoji':'📚', 'title':'Упорный студент', 'description':'Реши 10 задач', 'metric':'solved', 'goal':10},
    {'id':'thirty', 'emoji':'🎓', 'title':'Математик РХТУ', 'description':'Реши 30 задач', 'metric':'solved', 'goal':30},
    {'id':'streak', 'emoji':'🔥', 'title':'Пять подряд', 'description':'Серия из пяти решений', 'metric':'best_streak', 'goal':5},
    {'id':'xp', 'emoji':'⭐', 'title':'300 XP', 'description':'Заработай 300 опыта', 'metric':'xp', 'goal':300},
    {'id':'topics', 'emoji':'🧭', 'title':'Исследователь', 'description':'Реши задачи по четырём разным темам', 'metric':'topic_count', 'goal':4},
    {'id':'daily', 'emoji':'🌟', 'title':'Ежедневный герой', 'description':'Реши три ежедневных задания', 'metric':'daily_solved', 'goal':3},
]


def task_public(task, completed=False):
    """Данные для выдачи ученику без раскрытия правильного ответа заранее."""
    out = {'task_id': task['task_id'], 'topic': task['topic'], 'difficulty': task['difficulty'],
           'topic_name': TOPICS[task['topic']], 'question_latex': task['question_latex'],
           'graph': json.loads(task['graph']) if isinstance(task['graph'], str) else task['graph'],
           'possible_xp': DIFFICULTIES[task['difficulty']],
           'daily': bool(task['daily_key']), 'completed': bool(task['completed'])}
    if completed:
        out.update(answer_latex=task['answer_latex'], explanation=task['explanation'],
                   steps=json.loads(task['steps']), correct=bool(task['correct']))
    return out


def insert_task(con, user_id, task, task_id, daily_key=''):
    con.execute('''INSERT INTO tasks
                   (task_id, user_id, topic, difficulty, question_latex,
                    expected, answer_latex, hint, explanation, graph, steps, daily_key, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (task_id, user_id, task.topic, task.difficulty, task.question_latex,
                 sp.sstr(task.answer), task.answer_latex, task.hint,
                 task.explanation, json.dumps(task.graph), json.dumps(task.steps),
                 daily_key, int(time.time())))


def validate_init_data(raw: str) -> tuple[int, str]:
    """Telegram HMAC, а не доверие к initDataUnsafe или данным с клиента."""
    if DEMO_MODE and not raw:
        return 123450000, 'Студент #DEMO'
    if not BOT_TOKEN:
        raise HTTPException(503, 'Не задан BOT_TOKEN на сервере.')
    if not raw or len(raw) > 8192:
        raise HTTPException(401, 'Открой приложение из Telegram, а не обычным браузером.')
    try:
        pairs = parse_qsl(raw, keep_blank_values=True, strict_parsing=True)
        data = dict(pairs)
        received = data.pop('hash')
        # Для HMAC по BOT_TOKEN исключается только hash.
        # signature (Ed25519) остаётся в data-check-string, если Telegram её прислал.
        if len(pairs) != len({key for key, _ in pairs}):
            raise ValueError('Повторяющийся параметр')
        auth_date = int(data['auth_date'])
        now = int(time.time())
        if now - auth_date > 86400 or auth_date - now > 300:
            raise ValueError('Устаревшая авторизация')
        check_string = '\n'.join(f'{key}={value}' for key, value in sorted(data.items()))
        secret = hmac.new(b'WebAppData', BOT_TOKEN.encode(), hashlib.sha256).digest()
        expected_hash = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(received, expected_hash):
            raise ValueError('Неверная подпись')
        user = json.loads(data['user'])
        user_id = int(user['id'])
        if user_id <= 0:
            raise ValueError('Неверный ID')
        return user_id, f'Студент #{user_id % 10000:04d}'
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        # Не логируем initData, hash, user и BOT_TOKEN: это секретные данные.
        # Только тип ошибки, чтобы можно было найти причину по журналу Render.
        reason = str(exc)
        log.warning('Telegram Mini App auth: %s', reason if reason in (
            'Устаревшая авторизация', 'Неверная подпись', 'Повторяющийся параметр',
            'Неверный ID') else type(exc).__name__)
        if reason == 'Неверная подпись':
            message = ('Подпись Telegram не совпадает. Проверь, что BOT_TOKEN на Render '
                       'принадлежит именно боту, из которого открыто приложение.')
        elif reason == 'Устаревшая авторизация':
            message = 'Срок авторизации истёк. Полностью закрой Mini App и открой его из Telegram заново.'
        else:
            message = 'Не удалось проверить данные Telegram. Открой Mini App из меню своего бота.'
        raise HTTPException(401, message) from exc


def ensure_player(user_id: int, nickname: str):
    with db() as con:
        con.execute('''INSERT INTO players (user_id, nickname) VALUES (?, ?)
                       ON CONFLICT(user_id) DO UPDATE SET nickname=excluded.nickname''',
                    (user_id, nickname))


def profile_data(user_id: int) -> dict:
    with db() as con:
        p = con.execute('SELECT * FROM players WHERE user_id=?', (user_id,)).fetchone()
        topics = con.execute('SELECT COUNT(DISTINCT topic) AS n FROM tasks WHERE user_id=? AND correct=1', (user_id,)).fetchone()['n']
        dailies = con.execute("SELECT COUNT(*) AS n FROM tasks WHERE user_id=? AND daily_key<>'' AND correct=1", (user_id,)).fetchone()['n']
    achievements = []
    for ach in ACHIEVEMENTS:
        value = {'topic_count': topics, 'daily_solved': dailies}.get(ach['metric'])
        if value is None:
            value = p[ach['metric']]
        achievements.append({**ach, 'progress': min(value, ach['goal']), 'unlocked': value >= ach['goal']})
    return {'achievements': achievements, 'daily_solved': dailies, 'nickname': p['nickname'], 'xp': p['xp'], 'level': p['xp'] // 100 + 1,
            'progress': p['xp'] % 100, 'solved': p['solved'], 'mistakes': p['mistakes'],
            'streak': p['streak'], 'best_streak': p['best_streak']}


class Auth(BaseModel):
    init_data: str = ''


class NewTask(Auth):
    topic: str
    difficulty: str
    course_section: str | None = Field(default=None, max_length=40)
    variant: int | None = Field(default=None, ge=1, le=VARIANTS, strict=True)


class TaskAction(Auth):
    task_id: str = Field(min_length=8, max_length=80)


class Submission(TaskAction):
    answer: str = Field(min_length=1, max_length=150)


class FeedbackSubmission(Auth):
    rating: int = Field(ge=1, le=5, strict=True)
    category: str = Field(max_length=24)
    message: str = Field(min_length=5, max_length=2000)


FEEDBACK_CATEGORIES = {
    'general': 'Общее впечатление', 'bug': 'Ошибка',
    'idea': 'Предложение', 'math': 'Задания и теория', 'interface': 'Удобство интерфейса'
}


def reserve_feedback_attempt(user_id: int) -> None:
    now = int(time.time())
    with db() as con:
        changed = con.execute("""INSERT INTO feedback_limits (user_id, last_attempt)
            VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET last_attempt=excluded.last_attempt
            WHERE feedback_limits.last_attempt <= ?""", (user_id, now, now - FEEDBACK_COOLDOWN))
        if changed.rowcount != 1:
            raise HTTPException(429, 'Между отправками отзывов должно пройти две минуты.')


@app.post('/api/feedback')
def submit_feedback(payload: FeedbackSubmission):
    user_id, _ = validate_init_data(payload.init_data)
    if DEMO_MODE:
        raise HTTPException(503, 'Отправка отзывов доступна только в опубликованном приложении.')
    if not re.fullmatch(r'[a-zA-Z0-9]{5,32}', FEEDBACK_FORM_ID):
        raise HTTPException(503, 'Команда ещё не подключила почту для отзывов. Попробуй позже.')
    message = payload.message.strip()
    if len(message) < 5 or payload.category not in FEEDBACK_CATEGORIES:
        raise HTTPException(400, 'Выбери тему и напиши отзыв (от 5 символов).')
    reserve_feedback_attempt(user_id)
    # На внешний сервис передаём только добровольно введённый отзыв и оценку.
    # Никаких Telegram ID, имён, initData, токенов или почты студента.
    try:
        response = httpx.post(
            'https://formspree.io/f/' + FEEDBACK_FORM_ID,
            json={'subject': 'Math Quest — новый отзыв',
                  'Оценка': f'{payload.rating}/5',
                  'Тема': FEEDBACK_CATEGORIES[payload.category],
                  'message': message},
            headers={'Accept': 'application/json'}, timeout=12.0, follow_redirects=False,
        )
        result = response.json()
        if not response.is_success or not isinstance(result, dict) or result.get('ok') is not True:
            log.warning('Feedback provider did not accept submission: HTTP %s', response.status_code)
            raise HTTPException(502, 'Сервис отзывов не подтвердил отправку. Текст остался в форме; попробуй через две минуты.')
    except (httpx.HTTPError, ValueError):
        log.warning('Feedback provider connection or response error')
        raise HTTPException(502, 'Не удалось подтвердить отправку отзыва. Текст остался в форме; попробуй через две минуты.')
    return {'ok': True}


@app.get('/')
def index():
    return FileResponse(BASE / 'static' / 'index.html')


@app.get('/health')
def health():
    return {'ok': True, 'service': 'math-quest-miniapp'}


@app.post('/api/profile')
def profile(payload: Auth):
    user_id, nickname = validate_init_data(payload.init_data)
    ensure_player(user_id, nickname)
    return profile_data(user_id)


@app.post('/api/leaderboard')
def leaderboard(payload: Auth):
    user_id, nickname = validate_init_data(payload.init_data)
    ensure_player(user_id, nickname)
    with db() as con:
        rows = con.execute('''SELECT nickname, xp, solved FROM players
                              ORDER BY xp DESC, solved DESC LIMIT 20''').fetchall()
    return {'leaders': [dict(row) for row in rows]}


@app.post('/api/task')
def new_task(payload: NewTask):
    user_id, nickname = validate_init_data(payload.init_data)
    ensure_player(user_id, nickname)
    if payload.topic not in TOPICS or payload.difficulty not in DIFFICULTIES:
        raise HTTPException(400, 'Неизвестная тема или сложность.')
    course = None
    if payload.course_section is not None:
        section = SECTIONS.get(payload.course_section)
        if section is None or section[0] != payload.topic or payload.variant is None:
            raise HTTPException(400, 'Выбери корректный раздел и номер варианта РХТУ.')
        task = make_course_task(payload.course_section, payload.variant - 1)
        course = {'section': payload.course_section, 'variant': payload.variant,
                  'total': VARIANTS, 'title': section[1], 'source': section[2]}
    else:
        if payload.variant is not None:
            raise HTTPException(400, 'Номер варианта доступен в режиме РХТУ.')
        task = make_task(payload.topic, payload.difficulty)
    task_id = secrets.token_urlsafe(18)
    with db() as con:
        # Чистим старые задачи; пользователям показываем только актуальные задачи.
        # Сохраняем решённые задания: они нужны для достижений и статистики.
        con.execute("DELETE FROM tasks WHERE created_at < ? AND completed=0 AND daily_key=''",
                    (int(time.time()) - 86400,))
        insert_task(con, user_id, task, task_id)
    return {'task_id': task_id, 'topic': task.topic, 'difficulty': task.difficulty,
            'topic_name': TOPICS[task.topic], 'question_latex': task.question_latex,
            'graph': task.graph, 'possible_xp': DIFFICULTIES[task.difficulty], 'daily': False, 'course': course}


def owned_task(con: sqlite3.Connection, task_id: str, user_id: int):
    row = con.execute('SELECT * FROM tasks WHERE task_id=? AND user_id=?', (task_id, user_id)).fetchone()
    if row is None or row['created_at'] < time.time() - 86400:
        raise HTTPException(404, 'Задача не найдена. Возьми новую задачу.')
    return row


@app.post('/api/daily')
def daily(payload: Auth):
    user_id, nickname = validate_init_data(payload.init_data)
    ensure_player(user_id, nickname)
    day = datetime.now(timezone.utc).date().isoformat()
    with db() as con:
        # INSERT/SELECT находится в одной транзакции.
        # Для SQLite защищаемся BEGIN IMMEDIATE; в Postgres возможную гонку
        # при первом запросе разрешает уникальный ключ daily_assignments.
        con.execute('BEGIN IMMEDIATE')
        found = con.execute('SELECT task_id FROM daily_assignments WHERE user_id=? AND day=?',
                            (user_id, day)).fetchone()
        if not found:
            topics = list(TOPICS)
            number = datetime.now(timezone.utc).date().toordinal()
            topic = topics[number % len(topics)]
            difficulty = ('easy', 'medium', 'hard')[number % 3]
            task = make_task(topic, difficulty)
            task_id = secrets.token_urlsafe(18)
            insert_task(con, user_id, task, task_id, day)
            if USE_POSTGRES:
                con.execute('INSERT INTO daily_assignments (user_id,day,task_id) VALUES (?,?,?) ON CONFLICT (user_id,day) DO NOTHING',
                            (user_id,day,task_id))
            else:
                con.execute('INSERT INTO daily_assignments (user_id,day,task_id) VALUES (?,?,?)',
                            (user_id,day,task_id))
            found = con.execute('SELECT task_id FROM daily_assignments WHERE user_id=? AND day=?',
                                (user_id,day)).fetchone()
        row = con.execute('SELECT * FROM tasks WHERE task_id=? AND user_id=?',
                          (found['task_id'],user_id)).fetchone()
    return {'date': day, 'bonus_xp': 25,
            'task': task_public(row, completed=bool(row['completed']))}


@app.post('/api/hint')
def hint(payload: TaskAction):
    user_id, _ = validate_init_data(payload.init_data)
    with db() as con:
        task = owned_task(con, payload.task_id, user_id)
        if task['completed']:
            raise HTTPException(409, 'Задача уже завершена.')
        con.execute('UPDATE tasks SET used_hint=1 WHERE task_id=?', (payload.task_id,))
        return {'hint': task['hint'], 'possible_xp': max(5, DIFFICULTIES[task['difficulty']] // 2)}


@app.post('/api/skip')
def skip(payload: TaskAction):
    user_id, _ = validate_init_data(payload.init_data)
    with db() as con:
        con.execute('BEGIN IMMEDIATE')
        task = owned_task(con, payload.task_id, user_id)
        if task['completed']:
            raise HTTPException(409, 'Задача уже завершена.')
        con.execute('UPDATE tasks SET completed=1 WHERE task_id=?', (payload.task_id,))
        con.execute('UPDATE players SET streak=0 WHERE user_id=?', (user_id,))
    return {'answer_latex': task['answer_latex'], 'explanation': task['explanation'],
            'steps': json.loads(task['steps']), 'profile': profile_data(user_id)}


@app.post('/api/check')
def check(payload: Submission):
    user_id, _ = validate_init_data(payload.init_data)
    # Парсить до открытия транзакции: не блокируем SQLite на символьных вычислениях.
    try:
        user_expr = parse_answer(payload.answer)
        if sp.count_ops(user_expr) > 100:
            raise ValueError('Слишком длинное выражение. Попробуй его упростить.')
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    with db() as con:
        row = owned_task(con, payload.task_id, user_id)
        if row['completed']:
            raise HTTPException(409, 'Эта задача уже проверена.')
        # Expected берётся исключительно из серверной БД; строка от пользователя
        # проходит только безопасный парсер parse_answer.
        expected = parse_answer(row['expected'])
        if row['topic'] != 'integral' and user_expr.has(sp.Symbol('C', real=True)):
            raise HTTPException(400, 'Константа C допустима только в неопределённом интеграле.')
        graph = json.loads(row['graph']) if isinstance(row['graph'], str) else row['graph']
        correct = is_correct(row['topic'], expected, user_expr, domain_positive=bool(graph.get('domain_positive')))
        con.execute('BEGIN IMMEDIATE')
        row = owned_task(con, payload.task_id, user_id)
        if row['completed']:
            raise HTTPException(409, 'Эта задача уже проверена.')
        if correct:
            p = con.execute('SELECT streak FROM players WHERE user_id=?', (user_id,)).fetchone()
            streak = p['streak'] + 1
            base = DIFFICULTIES[row['difficulty']]
            reward = (max(5, base // 2) if row['used_hint'] else base) + (10 if streak % 5 == 0 else 0)
            if row['daily_key']:
                reward += 25
            con.execute('UPDATE tasks SET completed=1, correct=1 WHERE task_id=?', (payload.task_id,))
            greatest = 'GREATEST' if USE_POSTGRES else 'MAX'
            con.execute(f'''UPDATE players SET xp=xp+?, solved=solved+1,
                           streak=?, best_streak={greatest}(best_streak, ?) WHERE user_id=?''',
                        (reward, streak, streak, user_id))
        else:
            reward = 0
            # Одну ошибку за одну задачу учитываем один раз; ответ можно исправить.
            if not row['mistaken']:
                con.execute('UPDATE tasks SET mistaken=1 WHERE task_id=?', (payload.task_id,))
                con.execute('UPDATE players SET mistakes=mistakes+1, streak=0 WHERE user_id=?', (user_id,))
    if correct:
        return {'correct': True, 'xp_gained': reward,
                'answer_latex': row['answer_latex'],
                'explanation': row['explanation'], 'steps': json.loads(row['steps']),
                'profile': profile_data(user_id)}
    return {'correct': False, 'xp_gained': 0,
            'message': 'Пока не совпадает. Проверь вычисления или возьми подсказку.'}


@app.post('/telegram')
async def telegram_hook(request: Request):
    if not BOT_TOKEN or not hmac.compare_digest(
        request.headers.get('X-Telegram-Bot-Api-Secret-Token', ''), WEBHOOK_SECRET
    ):
        raise HTTPException(403, 'Forbidden')
    update = await request.json()
    message = update.get('message') or {}
    text = str(message.get('text') or '').strip()
    chat = message.get('chat') or {}
    chat_id = chat.get('id')
    if chat.get('type') == 'private' and chat_id and (text.startswith('/start') or text.startswith('/help')):
        message_payload = {'chat_id': chat_id,
                           'text': '🎓 Math Quest | РХТУ\nРешай математические задачи и изучай их на графиках!\nНажми кнопку ниже.',
                           'reply_markup': {'inline_keyboard': [[
                               {'text': '📈 Открыть Math Quest', 'web_app': {'url': APP_URL}}
                           ]]}}
        try:
            async with httpx.AsyncClient(timeout=8) as client:
                result = await client.post(f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage',
                                           json=message_payload)
                result.raise_for_status()
        except httpx.HTTPError as exc:
            log.warning('Не удалось отправить /start: %s', exc)
    return {'ok': True}
