"""Tarot deck loading and card drawing logic."""

from __future__ import annotations

import json
import random
from functools import lru_cache
from typing import Any

from app.config import BASE_DIR

DATA_FILE = BASE_DIR / "data" / "tarot_cards.json"

SPREAD_POSITIONS: dict[str, list[str]] = {
    "single": ["今日指引"],
    "three_card": ["過去", "現在", "未來"],
}

SPREAD_LABELS: dict[str, str] = {
    "single": "單張每日運勢",
    "three_card": "三張時間之流（過去／現在／未來）",
}


@lru_cache(maxsize=1)
def load_deck() -> list[dict[str, Any]]:
    """Load the Tarot card deck from the bundled JSON dataset."""
    with DATA_FILE.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def draw_cards(spread_type: str) -> list[dict[str, Any]]:
    """Draw unique cards for the requested spread with random upright/reversed orientation."""
    positions = SPREAD_POSITIONS.get(spread_type)
    if not positions:
        raise ValueError(f"Unsupported spread type: {spread_type}")

    deck = load_deck()
    selected = random.sample(deck, k=len(positions))

    drawn: list[dict[str, Any]] = []
    for position, card in zip(positions, selected):
        is_reversed = random.random() < 0.35
        drawn.append(
            {
                "position": position,
                "id": card["id"],
                "numeral": card["numeral"],
                "symbol": card["symbol"],
                "name_zh": card["name_zh"],
                "name_en": card["name_en"],
                "arcana": card.get("arcana", "major"),
                "suit": card.get("suit", "major"),
                "suit_zh": card.get("suit_zh", "大阿爾克那"),
                "image_url": card.get("image_url", ""),
                "orientation": "reversed" if is_reversed else "upright",
                "orientation_zh": "逆位" if is_reversed else "正位",
                "keywords": card["keywords"],
                "meaning": card["reversed"] if is_reversed else card["upright"],
            }
        )
    return drawn
