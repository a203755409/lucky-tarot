"""AI Tarot interpretation service supporting Gemini and OpenAI via httpx."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import Settings
from app.services.tarot_service import SPREAD_LABELS

logger = logging.getLogger(__name__)


def _build_prompt(question: str, spread_type: str, cards: list[dict[str, Any]]) -> str:
    spread_label = SPREAD_LABELS.get(spread_type, spread_type)
    lines = [
        "你是一位溫柔、富有洞察力且理性務實的繁體中文偉特塔羅（Rider-Waite）占卜師。",
        "請根據提問者的問題與抽出的 78 張偉特塔羅牌，提供有溫度、具體且具啟發性的解讀。",
        "輸出規則：",
        "1. 使用繁體中文，語氣溫暖、清楚，避免恐怖或宿命論說法。",
        "2. 使用純文字段落（不要用 Markdown 粗體星號 **）。",
        "3. 結構包含：【整體能量】、【逐張解讀】、【給你的行動建議】，總字數約 220～380 字。",
        "",
        f"牌陣類型：{spread_label}",
        f"提問者的問題：{question}",
        "抽出的牌：",
    ]
    for card in cards:
        kw = "、".join(card["keywords"])
        lines.append(
            f"- {card['position']}：{card['name_zh']}（{card['name_en']}，{card['orientation_zh']}）｜關鍵字：{kw}"
        )
    return "\n".join(lines)


def _builtin_interpretation(
    question: str, spread_type: str, cards: list[dict[str, Any]]
) -> str:
    spread_label = SPREAD_LABELS.get(spread_type, spread_type)
    sections = [
        f"【整體能量】\n針對你的問題「{question}」，{spread_label}呈現出的核心訊息如下：",
        "【逐張解讀】",
    ]
    for card in cards:
        kw = "、".join(card["keywords"])
        sections.append(
            f"• {card['position']}｜{card['name_zh']}（{card['orientation_zh']}）\n"
            f"  關鍵字：{kw}\n"
            f"  {card['meaning']}"
        )
    sections.append(
        "【給你的行動建議】\n"
        "把這組牌面當作一面照見內心的鏡子：先接納目前的感受，再挑一件今天就能做的小行動往前推進。"
        "（提示：在 .env 或 Vercel 環境變數設定 GEMINI_API_KEY 或 OPENAI_API_KEY 後，即可開啟專屬 AI 深度解牌。）"
    )
    return "\n\n".join(sections)


async def _call_gemini(prompt: str, settings: Settings) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.8,
            "maxOutputTokens": 900,
        },
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        response = await client.post(
            url,
            params={"key": settings.gemini_api_key},
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    candidates = data.get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
    text = "".join(part.get("text", "") for part in parts).strip()
    if not text:
        raise ValueError("Gemini returned an empty interpretation.")
    return text


async def _call_openai(prompt: str, settings: Settings) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    payload = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": "你是一位溫柔、洞察力強的繁體中文塔羅占卜師。",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.8,
        "max_tokens": 900,
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    choices = data.get("choices") or []
    message = (choices[0].get("message") or {}) if choices else {}
    text = (message.get("content") or "").strip()
    if not text:
        raise ValueError("OpenAI returned an empty interpretation.")
    return text


async def generate_interpretation(
    question: str,
    spread_type: str,
    cards: list[dict[str, Any]],
    settings: Settings,
) -> tuple[str, str]:
    """Generate a personalized reading using Gemini, OpenAI, or built-in meanings.

    Returns (interpretation_text, provider_used).
    """
    provider = settings.active_ai_provider
    if provider == "builtin":
        return _builtin_interpretation(question, spread_type, cards), "builtin"

    prompt = _build_prompt(question, spread_type, cards)
    try:
        if provider == "gemini":
            text = await _call_gemini(prompt, settings)
            return text, "gemini"
        if provider == "openai":
            text = await _call_openai(prompt, settings)
            return text, "openai"
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.warning("AI provider '%s' failed (%s); falling back to built-in.", provider, exc)

    return _builtin_interpretation(question, spread_type, cards), "builtin"
