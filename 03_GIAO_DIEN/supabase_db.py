"""PostgreSQL / Supabase persistence backend matching database.py's SQL Server interface."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import warnings
from datetime import datetime, timezone
from typing import Any

FEEDBACK_STATUSES = ('Chờ xem xét', 'Đã xác minh', 'Không chấp nhận')
_SCHEMA_READY = False


def postgres_connection_string() -> str | None:
    for env_name in ('SUPABASE_DB_URL', 'DATABASE_URL', 'POSTGRES_URL', 'Text_Sense'):
        val = os.environ.get(env_name, '').strip().strip('"').strip("'")
        if val.startswith('DATABASE_URL='):
            val = val.split('=', 1)[1].strip().strip('"').strip("'")
        if val.startswith(('postgres://', 'postgresql://')):
            return val
    return None


def _get_psycopg():
    import psycopg  # type: ignore
    return psycopg


def _iso(value) -> str | None:
    if value is None:
        return None
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    return str(value)


def _hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 120_000)
    return digest.hex(), salt.hex()


def _connect():
    dsn = postgres_connection_string()
    if not dsn:
        raise RuntimeError('Chưa cấu hình SUPABASE_DB_URL hoặc DATABASE_URL.')
    psycopg = _get_psycopg()
    conn = psycopg.connect(dsn, connect_timeout=8)
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn) -> None:
    global _SCHEMA_READY
    if _SCHEMA_READY:
        return
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id SERIAL PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                display_name VARCHAR(100) NOT NULL,
                password_hash VARCHAR(200) NOT NULL,
                password_salt VARCHAR(100) NOT NULL,
                auth_provider VARCHAR(30) NOT NULL DEFAULT 'local',
                created_utc TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            CREATE TABLE IF NOT EXISTS training_runs (
                run_id SERIAL PRIMARY KEY,
                started_utc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                completed_utc TIMESTAMPTZ,
                task VARCHAR(30) NOT NULL,
                status VARCHAR(30) NOT NULL,
                model_path VARCHAR(260),
                accuracy DOUBLE PRECISION,
                macro_f1 DOUBLE PRECISION,
                precision_positive DOUBLE PRECISION,
                recall_positive DOUBLE PRECISION,
                f1_positive DOUBLE PRECISION,
                manifest_sha256 CHAR(64),
                metrics_json TEXT,
                log_text TEXT
            );
            CREATE TABLE IF NOT EXISTS prediction_batches (
                batch_id SERIAL PRIMARY KEY,
                created_utc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                task VARCHAR(30) NOT NULL,
                source_name VARCHAR(260) NOT NULL,
                row_count INT NOT NULL,
                upload_bytes BIGINT NOT NULL,
                upload_sha256 CHAR(64) NOT NULL,
                user_id INT NULL REFERENCES users(user_id)
            );
            CREATE TABLE IF NOT EXISTS predictions (
                prediction_id BIGSERIAL PRIMARY KEY,
                batch_id INT NOT NULL REFERENCES prediction_batches(batch_id) ON DELETE CASCADE,
                row_number INT NOT NULL,
                input_text TEXT NOT NULL,
                predicted_label INT NULL,
                label_name VARCHAR(40) NULL,
                status VARCHAR(100) NOT NULL
            );
            CREATE INDEX IF NOT EXISTS ix_predictions_batch ON predictions(batch_id, row_number);
            CREATE TABLE IF NOT EXISTS user_feedback (
                feedback_id BIGSERIAL PRIMARY KEY,
                created_utc TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                source_name VARCHAR(260) NOT NULL,
                model_prediction VARCHAR(40) NOT NULL,
                suggested_label VARCHAR(40),
                user_note TEXT,
                input_text TEXT NOT NULL,
                batch_id INT NULL,
                row_number INT NULL,
                prediction_id BIGINT NULL,
                reason_category VARCHAR(80),
                status VARCHAR(40) NOT NULL DEFAULT 'Chờ xem xét',
                user_id INT NULL REFERENCES users(user_id)
            );
        """)
    conn.commit()
    _SCHEMA_READY = True


def status() -> dict[str, Any]:
    dsn = postgres_connection_string()
    if not dsn:
        return {'configured': False, 'available': False, 'message': 'Chưa cấu hình DATABASE_URL.'}
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {
            'configured': True,
            'available': True,
            'message': 'Đã kết nối Supabase (PostgreSQL); lịch sử được lưu trực tuyến.',
        }
    except Exception as exc:
        return {
            'configured': True,
            'available': False,
            'message': f'Không kết nối được Supabase: {type(exc).__name__}: {exc}',
        }


def create_user(username: str, display_name: str, password: str) -> dict[str, Any]:
    clean_user = (username or '').strip().lower()
    clean_name = (display_name or '').strip()
    if len(clean_user) < 3 or len(clean_user) > 60:
        raise ValueError('Tên đăng nhập phải từ 3 đến 60 ký tự.')
    if not clean_name:
        raise ValueError('Tên hiển thị không được để trống.')
    if len(password or '') < 6:
        raise ValueError('Mật khẩu phải có ít nhất 6 ký tự.')
    pwd_hash, salt_hex = _hash_password(password)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM users WHERE username = %s", (clean_user,))
            if cur.fetchone():
                raise ValueError('Tên đăng nhập hoặc email đã được sử dụng.')
            cur.execute(
                """
                INSERT INTO users (username, display_name, password_hash, password_salt, auth_provider)
                VALUES (%s, %s, %s, %s, 'local')
                RETURNING user_id, username, display_name, auth_provider, created_utc
                """,
                (clean_user, clean_name[:100], pwd_hash, salt_hex),
            )
            row = cur.fetchone()
        conn.commit()
    return {
        'user_id': int(row[0]),
        'username': row[1],
        'display_name': row[2],
        'auth_provider': row[3],
        'created_utc': _iso(row[4]),
    }


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    clean_user = (username or '').strip().lower()
    if not clean_user or not password:
        return None
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT user_id, username, display_name, password_hash, password_salt, auth_provider
                FROM users WHERE username = %s
                """,
                (clean_user,),
            )
            row = cur.fetchone()
    if not row or row[5] != 'local':
        return None
    computed, _ = _hash_password(password, row[4])
    if not hmac.compare_digest(computed, row[3]):
        return None
    return {'user_id': int(row[0]), 'username': row[1], 'display_name': row[2], 'auth_provider': row[5]}


def upsert_oauth_user(email: str, display_name: str, provider: str = 'google') -> dict[str, Any]:
    clean_email = (email or '').strip().lower()
    if not clean_email or '@' not in clean_email:
        raise ValueError('Email không hợp lệ.')
    clean_name = (display_name or clean_email.split('@')[0]).strip()[:100]
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (username, display_name, password_hash, password_salt, auth_provider)
                VALUES (%s, %s, 'oauth', 'oauth', %s)
                ON CONFLICT (username) DO UPDATE SET display_name = EXCLUDED.display_name
                RETURNING user_id, username, display_name, auth_provider
                """,
                (clean_email, clean_name, provider[:30]),
            )
            row = cur.fetchone()
        conn.commit()
    return {'user_id': int(row[0]), 'username': row[1], 'display_name': row[2], 'auth_provider': row[3]}


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id, username, display_name, auth_provider, created_utc FROM users WHERE user_id = %s",
                (int(user_id),),
            )
            row = cur.fetchone()
    if not row:
        return None
    return {
        'user_id': int(row[0]),
        'username': row[1],
        'display_name': row[2],
        'auth_provider': row[3],
        'created_utc': _iso(row[4]),
    }


def record_training_run(task: str, status_val: str, model_path: str | None = None,
                        metrics: dict | None = None, log_text: str | None = None,
                        manifest_sha256: str | None = None) -> int | None:
    try:
        report = (metrics or {}).get('classification_report', {})
        pos_label = (metrics or {}).get('class_names', {}).get('1', '1')
        pos_report = report.get(pos_label, {})
        now = datetime.now(timezone.utc)
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO training_runs
                        (started_utc, completed_utc, task, status, model_path, accuracy, macro_f1,
                         precision_positive, recall_positive, f1_positive, manifest_sha256, metrics_json, log_text)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING run_id
                    """,
                    (
                        now, now, task, status_val, model_path,
                        (metrics or {}).get('accuracy'), (metrics or {}).get('f1_macro'),
                        pos_report.get('precision'), pos_report.get('recall'), pos_report.get('f1-score'),
                        manifest_sha256,
                        json.dumps(metrics, ensure_ascii=False) if metrics is not None else None,
                        log_text,
                    ),
                )
                run_id = int(cur.fetchone()[0])
            conn.commit()
            return run_id
    except Exception as exc:
        warnings.warn(f'Không ghi được training run vào Supabase: {exc}', RuntimeWarning, stacklevel=2)
        return None


def list_training_runs(limit: int = 50) -> list[dict]:
    safe_limit = max(1, min(int(limit), 500))
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT run_id, started_utc, completed_utc, task, status, model_path,
                       accuracy, macro_f1, precision_positive, recall_positive, f1_positive, manifest_sha256
                FROM training_runs ORDER BY run_id DESC LIMIT %s
                """,
                (safe_limit,),
            )
            rows = cur.fetchall()
    return [
        {
            'run_id': int(r[0]), 'started_utc': _iso(r[1]), 'completed_utc': _iso(r[2]),
            'task': r[3], 'status': r[4], 'model_path': r[5],
            'accuracy': r[6], 'macro_f1': r[7], 'precision_positive': r[8],
            'recall_positive': r[9], 'f1_positive': r[10], 'manifest_sha256': r[11],
        }
        for r in rows
    ]


def record_user_feedback(source_name: str, model_prediction: str,
                         suggested_label: str | None, user_note: str | None,
                         input_text: str, batch_id: int | None = None,
                         row_number: int | None = None, prediction_id: int | None = None,
                         reason_category: str | None = None, user_id: int | None = None) -> int | None:
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO user_feedback
                        (source_name, model_prediction, suggested_label, user_note, input_text,
                         batch_id, row_number, prediction_id, reason_category, status, user_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Chờ xem xét', %s)
                    RETURNING feedback_id
                    """,
                    (
                        str(source_name)[:260],
                        str(model_prediction)[:40],
                        None if suggested_label is None else str(suggested_label)[:40],
                        None if user_note is None else str(user_note)[:2000],
                        str(input_text),
                        batch_id, row_number, prediction_id,
                        None if reason_category is None else str(reason_category)[:80],
                        None if user_id is None else int(user_id),
                    ),
                )
                fid = int(cur.fetchone()[0])
            conn.commit()
            return fid
    except Exception as exc:
        warnings.warn(f'Không ghi được phản hồi vào Supabase: {exc}', RuntimeWarning, stacklevel=2)
        return None


def list_user_feedback(status_filter: str = '', reason_filter: str = '',
                       search: str = '', page: int = 1, page_size: int = 20,
                       user_id: int | None = None) -> dict[str, Any]:
    safe_size = max(1, min(int(page_size), 100))
    safe_page = max(1, int(page))
    offset = (safe_page - 1) * safe_size

    where = []
    params: list[Any] = []
    if user_id is not None:
        where.append('user_id = %s')
        params.append(int(user_id))
    else:
        where.append('user_id IS NULL')
    if status_filter and status_filter in FEEDBACK_STATUSES:
        where.append('status = %s')
        params.append(status_filter)
    if reason_filter:
        where.append('reason_category = %s')
        params.append(reason_filter)
    if search:
        where.append('(input_text ILIKE %s OR COALESCE(user_note, \'\') ILIKE %s)')
        like = f'%{search}%'
        params.extend([like, like])

    where_sql = ('WHERE ' + ' AND '.join(where)) if where else ''
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM user_feedback {where_sql}", params)
            total = int(cur.fetchone()[0])
            cur.execute(
                f"""
                SELECT feedback_id, created_utc, source_name, model_prediction, suggested_label,
                       user_note, input_text, batch_id, row_number, prediction_id, reason_category, status
                FROM user_feedback {where_sql}
                ORDER BY feedback_id DESC LIMIT %s OFFSET %s
                """,
                [*params, safe_size, offset],
            )
            rows = cur.fetchall()
            uid_where = 'user_id = %s' if user_id is not None else 'user_id IS NULL'
            uid_params = [int(user_id)] if user_id is not None else []
            cur.execute(f"SELECT status, COUNT(*) FROM user_feedback WHERE {uid_where} GROUP BY status", uid_params)
            counts = {r[0]: int(r[1]) for r in cur.fetchall()}

    items = [
        {
            'feedback_id': int(r[0]), 'created_utc': _iso(r[1]), 'source_name': r[2],
            'model_prediction': r[3], 'suggested_label': r[4], 'user_note': r[5],
            'input_text': r[6], 'batch_id': r[7], 'row_number': r[8],
            'prediction_id': r[9], 'reason_category': r[10], 'status': r[11],
        }
        for r in rows
    ]
    return {'available': True, 'items': items, 'total': total, 'page': safe_page, 'page_size': safe_size, 'status_counts': counts}


def update_feedback_status(feedback_id: int, new_status: str) -> bool:
    if new_status not in FEEDBACK_STATUSES:
        raise ValueError(f'Trạng thái không hợp lệ: {new_status}')
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE user_feedback SET status = %s WHERE feedback_id = %s", (new_status, int(feedback_id)))
            updated = cur.rowcount > 0
        conn.commit()
    return updated


def record_prediction_batch(task: str, source_name: str, results: list[dict],
                            upload_bytes: int = 0, raw_bytes: bytes | None = None,
                            user_id: int | None = None) -> int | None:
    try:
        digest = hashlib.sha256(raw_bytes or b'').hexdigest()
        rows = []
        for index, result in enumerate(results, start=1):
            code = result.get('predicted_label')
            rows.append((
                index,
                '' if result.get('text') is None else str(result.get('text')),
                int(code) if code in (0, 1) else None,
                None if result.get('label_name') is None else str(result.get('label_name'))[:40],
                str(result.get('status', 'unknown'))[:100],
            ))
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO prediction_batches
                        (task, source_name, row_count, upload_bytes, upload_sha256, user_id)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING batch_id
                    """,
                    (task, str(source_name)[:260], len(rows), int(upload_bytes), digest,
                     None if user_id is None else int(user_id)),
                )
                batch_id = int(cur.fetchone()[0])
                cur.executemany(
                    """
                    INSERT INTO predictions (batch_id, row_number, input_text, predicted_label, label_name, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    [(batch_id, *row) for row in rows],
                )
            conn.commit()
            return batch_id
    except Exception as exc:
        warnings.warn(f'Không ghi được lịch sử dự đoán vào Supabase: {exc}', RuntimeWarning, stacklevel=2)
        return None


def list_prediction_batches(limit: int = 50, user_id: int | None = None) -> list[dict]:
    safe_limit = max(1, min(int(limit), 500))
    where_sql = 'WHERE b.user_id = %s' if user_id is not None else 'WHERE b.user_id IS NULL'
    params: list[Any] = [int(user_id)] if user_id is not None else []
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT b.batch_id, b.created_utc, b.task, b.source_name, b.row_count, b.upload_bytes,
                       SUM(CASE WHEN p.predicted_label = 1 THEN 1 ELSE 0 END) AS negative_count,
                       SUM(CASE WHEN p.predicted_label = 0 THEN 1 ELSE 0 END) AS non_negative_count
                FROM prediction_batches b
                LEFT JOIN predictions p ON p.batch_id = b.batch_id
                {where_sql}
                GROUP BY b.batch_id, b.created_utc, b.task, b.source_name, b.row_count, b.upload_bytes
                ORDER BY b.batch_id DESC LIMIT %s
                """,
                [*params, safe_limit],
            )
            rows = cur.fetchall()
    return [
        {
            'id': int(r[0]), 'batch_id': int(r[0]), 'created_utc': _iso(r[1]), 'task': r[2],
            'source_name': r[3], 'row_count': int(r[4]), 'upload_bytes': int(r[5]),
            'negative_count': int(r[6] or 0), 'non_negative_count': int(r[7] or 0),
            'analysis_type': 'Đơn lẻ' if r[3] == 'manual_input' else 'Hàng loạt',
        }
        for r in rows
    ]


def query_predictions_paginated(batch_id: int | None = None, label_filter: str = '',
                                search: str = '', date_from: str = '', date_to: str = '',
                                page: int = 1, page_size: int = 20,
                                user_id: int | None = None) -> dict[str, Any]:
    safe_size = max(1, min(int(page_size), 100))
    safe_page = max(1, int(page))
    offset = (safe_page - 1) * safe_size

    where = []
    params: list[Any] = []
    if user_id is not None:
        where.append('b.user_id = %s')
        params.append(int(user_id))
    else:
        where.append('b.user_id IS NULL')
    if batch_id is not None:
        where.append('p.batch_id = %s')
        params.append(int(batch_id))
    if label_filter in ('0', '1'):
        where.append('p.predicted_label = %s')
        params.append(int(label_filter))
    if search:
        where.append('(p.input_text ILIKE %s OR b.source_name ILIKE %s)')
        like = f'%{search}%'
        params.extend([like, like])
    if date_from:
        where.append('b.created_utc >= %s')
        params.append(date_from)
    if date_to:
        where.append('b.created_utc < (%s::date + INTERVAL \'1 day\')')
        params.append(date_to)

    where_sql = ('WHERE ' + ' AND '.join(where)) if where else ''
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(*) FROM predictions p JOIN prediction_batches b ON b.batch_id = p.batch_id {where_sql}",
                params,
            )
            total = int(cur.fetchone()[0])
            cur.execute(
                f"""
                SELECT p.prediction_id, p.batch_id, p.row_number, p.input_text, p.predicted_label,
                       p.label_name, p.status, b.created_utc, b.source_name
                FROM predictions p
                JOIN prediction_batches b ON b.batch_id = p.batch_id
                {where_sql}
                ORDER BY p.prediction_id DESC LIMIT %s OFFSET %s
                """,
                [*params, safe_size, offset],
            )
            rows = cur.fetchall()

    items = [
        {
            'prediction_id': int(r[0]), 'batch_id': int(r[1]), 'row_number': int(r[2]),
            'input_text': r[3], 'predicted_label': r[4], 'label_name': r[5],
            'status': r[6], 'created_utc': _iso(r[7]), 'source_name': r[8],
            'analysis_type': 'Đơn lẻ' if r[8] == 'manual_input' else 'Hàng loạt',
        }
        for r in rows
    ]
    return {'available': True, 'items': items, 'total': total, 'page': safe_page, 'page_size': safe_size}


def get_predictions(batch_id: int, user_id: int | None = None) -> list[dict]:
    where_uid = 'AND b.user_id = %s' if user_id is not None else 'AND b.user_id IS NULL'
    params: list[Any] = [int(batch_id)] + ([int(user_id)] if user_id is not None else [])
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT p.prediction_id, p.row_number, p.input_text, p.predicted_label, p.label_name, p.status
                FROM predictions p
                JOIN prediction_batches b ON b.batch_id = p.batch_id
                WHERE p.batch_id = %s {where_uid}
                ORDER BY p.row_number ASC
                """,
                params,
            )
            rows = cur.fetchall()
    return [
        {
            'prediction_id': int(r[0]), 'row_number': int(r[1]), 'input_text': r[2],
            'text': r[2], 'predicted_label': r[3], 'label_name': r[4], 'status': r[5],
        }
        for r in rows
    ]
