"""Postgres persistence helpers for Supabase / Neon (serverless-friendly)."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.config import Settings

logger = logging.getLogger(__name__)


def _serialize_row(row: dict[str, Any]) -> dict[str, Any]:
    created_at = row.get("created_at")
    if isinstance(created_at, datetime):
        row["created_at"] = created_at.isoformat()
    return row


def save_reading(
    settings: Settings,
    question: str,
    spread_type: str,
    cards: list[dict[str, Any]],
    interpretation: str,
    ai_provider: str,
) -> dict[str, Any] | None:
    """Persist a Tarot reading to Postgres. Returns saved record or None if DB disabled/failed."""
    if not settings.db_enabled:
        return None

    sql = """
        INSERT INTO tarot_readings (question, spread_type, cards, interpretation, ai_provider)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, question, spread_type, cards, interpretation, ai_provider, created_at;
    """
    try:
        with psycopg.connect(
            settings.database_url,
            connect_timeout=8,
            row_factory=dict_row,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (question, spread_type, Jsonb(cards), interpretation, ai_provider),
                )
                row = cur.fetchone()
            conn.commit()
        return _serialize_row(dict(row)) if row else None
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        logger.warning("Failed to save reading to Postgres: %s", exc)
        return None


def list_readings(settings: Settings, limit: int = 20) -> list[dict[str, Any]]:
    """Fetch recent Tarot readings ordered from newest to oldest."""
    if not settings.db_enabled:
        return []

    safe_limit = max(1, min(limit, 100))
    sql = """
        SELECT id, question, spread_type, cards, interpretation, ai_provider, created_at
        FROM tarot_readings
        ORDER BY created_at DESC
        LIMIT %s;
    """
    try:
        with psycopg.connect(
            settings.database_url,
            connect_timeout=8,
            row_factory=dict_row,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (safe_limit,))
                rows = cur.fetchall()
        return [_serialize_row(dict(row)) for row in rows]
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        logger.warning("Failed to query readings from Postgres: %s", exc)
        return []
