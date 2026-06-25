from config import SUPER_ADMIN_IDS
from database import is_db_admin


def user_display_name(user):
    if user.username:
        return f"@{user.username}"
    return user.full_name or str(user.id)


def is_super_admin(user_id):
    return int(user_id) in SUPER_ADMIN_IDS


def is_authorized(chat_id, user_id):
    return is_super_admin(user_id) or is_db_admin(chat_id, user_id)


async def require_admin(update):
    if is_authorized(update.effective_chat.id, update.effective_user.id):
        return True

    await update.message.reply_text("❌ 没有操作权限")
    return False
