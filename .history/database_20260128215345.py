# File: database.py
import os
import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from supabase import create_client, Client, PostgrestAPIError
from dotenv import load_dotenv

load_dotenv()

supabase: Client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

logger = logging.getLogger(__name__)

# ────────────────────────────────────────────────
# Вспомогательные функции
# ────────────────────────────────────────────────

def _utc_now_iso() -> str:
    """Текущее время в UTC в формате ISO 8601"""
    return datetime.now(timezone.utc).isoformat()


async def _execute(query):
    """
    Выполняет синхронный Supabase-запрос в отдельном потоке,
    чтобы не блокировать asyncio event loop.
    """
    try:
        return await asyncio.to_thread(query.execute)
    except PostgrestAPIError as e:
        logger.error("PostgREST API error: %s - %s", e.code, e.message)
        raise
    except Exception as e:
        logger.exception("Unexpected Supabase error in _execute")
        raise


async def set_telegram_id(tg_id: int):
    await _execute(supabase.rpc("set_telegram_id", {"tg_id": tg_id}))


# ────────────────────────────────────────────────
# users
# ────────────────────────────────────────────────

async def get_user(user_id: int) -> Optional[Dict]:
    resp = await _execute(
        supabase.table("users").select("*").eq("id", user_id).limit(1)
    )
    return resp.data[0] if resp.data else None


async def create_user(user_id: int, lang: str = 'ru', **kwargs) -> Dict:
    user_data = {"id": user_id, "lang": lang, **kwargs}
    resp = await _execute(supabase.table("users").insert(user_data))
    return resp.data[0]


async def update_user(user_id: int, **updates) -> Dict:
    resp = await _execute(
        supabase.table("users").update(updates).eq("id", user_id)
    )
    return resp.data[0]


# ────────────────────────────────────────────────
# studios
# ────────────────────────────────────────────────

async def search_studios(query: str) -> List[Dict]:
    """
    Поиск студий по short_name и name (регистронезависимо).
    Обход generated столбца search_normalized для избежания 500-й ошибки.
    """
    query = query.strip()
    if not query:
        return []

    query_upper = query.upper()
    logger.debug("Search query: '%s' (upper: '%s')", query, query_upper)

    try:
        resp = await _execute(
            supabase.table("studios")
            .select("id, short_name, name")
            .or_(f"short_name.ilike.%{query_upper}%,name.ilike.%{query_upper}%")
            .limit(20)
        )
        logger.info("Search result: %d studios found for '%s'", len(resp.data or []), query)
        return resp.data or []
    except Exception as e:
        logger.error("Search failed for '%s': %s", query, e, exc_info=True)
        return []


async def get_studio(studio_id: int) -> Optional[Dict]:
    resp = await _execute(
        supabase.table("studios").select("*").eq("id", studio_id).limit(1)
    )
    return resp.data[0] if resp.data else None


async def get_studio_rating(studio_id: int) -> Dict:
    resp = await _execute(
        supabase.rpc("get_studio_rating", {"studio": studio_id})
    )
    return resp.data[0] if resp.data else {"avg_rating": None, "count_total": 0, "count_verified": 0}


# ────────────────────────────────────────────────
# ratings
# ────────────────────────────────────────────────

async def check_existing_rating(user_id: int, studio_id: int) -> bool:
    await set_telegram_id(user_id)
    resp = await _execute(
        supabase.table("ratings")
        .select("id")
        .eq("user_id", user_id)
        .eq("studio_id", studio_id)
        .limit(1)
    )
    return bool(resp.data)


async def save_rating(
    user_id: int,
    studio_id: int,
    ratings: Dict[str, Decimal],
    skipped: List[str],
    verified_prints: str
) -> Dict:
    await set_telegram_id(user_id)

    rating_data = {
        "studio_id": studio_id,
        "user_id": user_id,
        "skipped_criteria": ",".join(skipped) if skipped else None,
        "verified_prints": verified_prints,
        **{k: float(v) for k, v in ratings.items()}
    }

    resp = await _execute(supabase.table("ratings").insert(rating_data))
    return resp.data[0]


async def check_rate_limit(user_id: int, limit_per_day: int = 5) -> bool:
    """
    Проверяет, не превысил ли пользователь лимит оценок за сутки.
    """
    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    ).isoformat()

    try:
        resp = await _execute(
            supabase.table("ratings")
            .select("id", count="exact")  # ← правильный способ: count="exact" + select любой колонки
            .eq("user_id", user_id)
            .gte("created_at", today_start)
        )
        count = resp.count if hasattr(resp, "count") else 0
        logger.debug("User %s ratings today: %d (limit %d)", user_id, count, limit_per_day)
        return count < limit_per_day
    except Exception as e:
        logger.error("check_rate_limit failed for user %s: %s", user_id, e, exc_info=True)
        return False  # безопасный дефолт: разрешаем оценку при ошибке


async def ban_user(admin_id: int, target_id: int, ban: bool = True) -> bool:
    if not is_admin(admin_id):
        return False
    await update_user(target_id, banned=ban)
    return True


async def ignore_user_ratings(admin_id: int, target_id: int, ignore: bool = True) -> bool:
    if not is_admin(admin_id):
        return False
    await update_user(target_id, ignore_ratings=ignore)
    return True


def is_admin(user_id: int) -> bool:
    admins = os.getenv('ADMIN_USER_IDS', '').split(',')
    return str(user_id) in [a.strip() for a in admins if a.strip()]
