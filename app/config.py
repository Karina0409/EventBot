import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x]
    NOTIFICATION_DAYS_BEFORE = int(os.getenv("NOTIFICATION_DAYS_BEFORE", 1))
    NOTIFICATION_MINUTES_BEFORE = int(os.getenv("NOTIFICATION_MINUTES_BEFORE", 10))
    
    @property
    def DATABASE_URL(self):
        # Важно: папка data для Render
        return "sqlite+aiosqlite:///./data/event_bot.db"

config = Config()