# File: database.py
import os
from supabase import create_client, Client
from dotenv import load_dotenv
from typing import Dict, List, Any, Optional
from decimal import Decimal

load_dotenv()

supabase: Client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

async def set_telegram_id(tg_id: int):
    await supabase.rpc("set_telegram_id", {"tg_id": tg_id})

async def get_user(user_id: int) -> Optional[Dict]:
    data = supabase.table("users").select("*").eq("id", user_id).execute().data
    return data[0] if data else None

async def create_user(user_id: int, lang: str = 'en', **kwargs) -> Dict:
    user_data = {"id": user_id, "lang": lang, **kwargs}
    return supabase.table("users").insert(user_data).execute().data[0]

async def update_user(user_id: int, **updates) -> Dict:
    return supabase.table("users").update(updates).eq("id", user_id).execute().data[0]

async def search_studios(query: str) -> List[Dict]:
    normalized_query = query.upper().replace(' ', '').replace('-', '')
    data = supabase.table("studios").select("id, short_name, name").ilike("search_normalized", f"%{normalized_query}%").execute().data
    return data

async def get_studio(studio_id: int) -> Optional[Dict]:
    data = supabase.table("studios").select("*").eq("id", studio_id).execute().data
    return data[0] if data else None

async def get_studio_rating(studio_id: int) -> Dict:
    data = supabase.rpc("get_studio_rating", {"studio": studio_id}).execute().data[0]
    return data

async def check_existing_rating(user_id: int, studio_id: int) -> bool:
    await set_telegram_id(user_id)
    data = supabase.table("ratings").select("id").eq("user_id", user_id).eq("studio_id", studio_id).execute().data
    return bool(data)

async def save_rating(user_id: int, studio_id: int, ratings: Dict[str, Decimal], skipped: List[str], verified_prints: str) -> Dict:
    await set_telegram_id(user_id)
    rating_data = {
        "studio_id": studio_id,
        "user_id": user_id,
        "skipped_criteria": ",".join(skipped),
        "verified_prints": verified_prints,
        **{k: float(v) for k, v in ratings.items()}
    }
    return supabase.table("ratings").insert(rating_data).execute().data[0]

async def check_rate_limit(user_id: int) -> bool:
    # Example: 5 ratings per day
    from datetime import datetime, timedelta
    today = datetime.now().date()
    start = today - timedelta(days=1)
    data = supabase.table("ratings").select("count(*)").eq("user_id", user_id).gte("created_at", start.isoformat()).execute().data[0]['count']
    return data < 5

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
    return str(user_id) in admins
