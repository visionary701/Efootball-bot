import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@sizning_kanalingiz")
DATABASE_URL = os.getenv("DATABASE_URL", "")

# Railway ba'zan postgres:// beradi, asyncpg uchun postgresql:// kerak
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Kanal havolasi (tugma uchun)
CHANNEL_URL = f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}"
