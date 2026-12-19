"""FastAPI application entry point for Starlight Tarot."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.config import BASE_DIR, get_settings
from app.db import list_readings, save_reading
from app.services.ai_service import generate_interpretation
from app.services.tarot_service import SPREAD_LABELS, draw_cards, load_deck

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="繁體中文 78 張偉特塔羅占卜 API — 支援單張每日運勢、三張時間之流、經典偉特牌面、AI 個人化解牌與雲端 Postgres 紀錄。",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class ReadingRequest(BaseModel):
    question: str = Field(
        default="請給我今天的指引",
        min_length=1,
        max_length=200,
        description="想占卜的問題",
    )
    spread_type: Literal["single", "three_card"] = Field(
        default="three_card",
        description="牌陣類型：single（單張）或 three_card（三張時間之流）",
    )


class ReadingResponse(BaseModel):
    id: int | None = None
    question: str
    spread_type: str
    spread_label: str
    cards: list[dict[str, Any]]
    interpretation: str
    ai_provider: str
    saved: bool
    created_at: str | None = None


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "app_name": settings.app_name,
            "ai_provider": settings.active_ai_provider,
            "db_enabled": settings.db_enabled,
        },
    )


@app.get("/history", response_class=HTMLResponse, include_in_schema=False)
async def history_page(request: Request) -> HTMLResponse:
    readings = list_readings(settings, limit=30) if settings.db_enabled else []
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={
            "app_name": settings.app_name,
            "db_enabled": settings.db_enabled,
            "readings": readings,
            "spread_labels": SPREAD_LABELS,
        },
    )


@app.get("/api/health", tags=["System"], summary="健康檢查與環境狀態")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "ai_provider": settings.active_ai_provider,
        "db_enabled": settings.db_enabled,
        "deck_size": len(load_deck()),
    }


@app.get("/api/cards", tags=["Tarot"], summary="取得完整塔羅牌庫")
async def get_cards() -> dict[str, Any]:
    deck = load_deck()
    return {"count": len(deck), "cards": deck}


@app.post(
    "/api/readings",
    response_model=ReadingResponse,
    tags=["Tarot"],
    summary="抽牌並產生塔羅解讀（可選寫入 Postgres）",
)
async def create_reading(payload: ReadingRequest) -> ReadingResponse:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="請輸入你想占卜的問題。")

    cards = draw_cards(payload.spread_type)
    interpretation, provider_used = await generate_interpretation(
        question=question,
        spread_type=payload.spread_type,
        cards=cards,
        settings=settings,
    )

    saved_row = save_reading(
        settings=settings,
        question=question,
        spread_type=payload.spread_type,
        cards=cards,
        interpretation=interpretation,
        ai_provider=provider_used,
    )

    return ReadingResponse(
        id=saved_row["id"] if saved_row else None,
        question=question,
        spread_type=payload.spread_type,
        spread_label=SPREAD_LABELS[payload.spread_type],
        cards=cards,
        interpretation=interpretation,
        ai_provider=provider_used,
        saved=saved_row is not None,
        created_at=saved_row["created_at"] if saved_row else None,
    )


@app.get("/api/readings", tags=["Tarot"], summary="查詢歷史占卜紀錄")
async def get_readings(
    limit: int = Query(default=20, ge=1, le=100, description="最多回傳筆數"),
) -> dict[str, Any]:
    if not settings.db_enabled:
        return {
            "db_enabled": False,
            "message": "尚未設定 DATABASE_URL，請於 .env 或 Vercel 環境變數填入 Supabase / Neon Postgres 連線字串。",
            "readings": [],
        }

    rows = list_readings(settings, limit=limit)
    return {
        "db_enabled": True,
        "count": len(rows),
        "readings": rows,
    }
