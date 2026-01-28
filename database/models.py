from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class User:
    user_id: int
    username: Optional[str]
    first_name: str
    trade_url: Optional[str]
    referrer_id: Optional[int]
    referral_count: int
    skin_received: bool
    created_at: datetime
    
@dataclass
class Referral:
    id: int
    referrer_id: int
    referred_id: int
    created_at: datetime
    is_valid: bool  # Проверка подписки на канал
