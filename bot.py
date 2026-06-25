from telegram.ext import ApplicationBuilder, CommandHandler

from config import TOKEN
from database import init_db
from handlers import (
    add_admin_cmd,
    admins_cmd,
    backup,
    del_admin_cmd,
    delete_record,
    edit_record,
    expense,
    export,
    help_cmd,
    income,
    list_records,
    logs,
    manage_records,
    myid,
    start,
    today,
    user_stat,
)


def main():
    if not TOKEN:
        print("错误：请设置环境变量 BOT_TOKEN")
        return

    init_db()

    app = ApplicationBuilder().token(TOKEN).build()

    handlers = [
        ("start", start),
        ("help", help_cmd),
        ("myid", myid),
        ("income", income),
        ("expense", expense),
        ("today", today),
        ("list", list_records),
        ("manage", manage_records),
        ("user", user_stat),
        ("delete", delete_record),
        ("edit", edit_record),
        ("export", export),
        ("backup", backup),
        ("logs", logs),
        ("addadmin", add_admin_cmd),
        ("deladmin", del_admin_cmd),
        ("admins", admins_cmd),
    ]

    for command, handler in handlers:
        app.add_handler(CommandHandler(command, handler))

    print("机器人已启动...")
    app.run_polling()


if __name__ == "__main__":
    main()
