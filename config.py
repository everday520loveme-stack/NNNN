import os

TOKEN = os.getenv("BOT_TOKEN", "").strip()
CURRENCY = os.getenv("CURRENCY", "NT$").strip()
DB_PATH = os.getenv("DB_PATH", "data/jizhang.db").strip()

SUPER_ADMIN_IDS = [
    int(x)
    for x in os.getenv("SUPER_ADMIN_IDS", "").replace(" ", "").split(",")
    if x.strip()
]
