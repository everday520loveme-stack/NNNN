import shutil
from pathlib import Path

from telegram import InputFile, Update
from telegram.ext import ContextTypes

from config import DB_PATH, SUPER_ADMIN_IDS
from database import (
    add_admin,
    add_record,
    delete_record as db_delete_record,
    edit_record as db_edit_record,
    get_logs_today,
    get_today_records,
    list_admins,
    now_info,
    remove_admin,
)
from excel_export import export_records_to_excel
from formatters import build_list_text, build_manage_list_text, build_today_text, money
from permissions import is_super_admin, require_admin, user_display_name


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(f"👤 我的ID\n\n{user.id}\n{user_display_name(user)}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ 记账机器人已启动\n\n输入 /help 查看指令。")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 指令\n\n"
        "/income 姓名 金额\n"
        "/expense 姓名 金额\n"
        "/today\n"
        "/list\n"
        "/manage\n"
        "/user 姓名\n"
        "/delete 编号\n"
        "/edit 编号 姓名 金额\n"
        "/export\n"
        "/backup\n"
        "/myid\n"
        "/admins"
    )


async def income(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    if len(context.args) != 2:
        await update.message.reply_text("格式：/income 姓名 金额")
        return

    person = context.args[0]

    try:
        amount = float(context.args[1])
    except ValueError:
        await update.message.reply_text("金额只能输入数字")
        return

    user = update.effective_user

    add_record(
        update.effective_chat.id,
        "入款",
        person,
        amount,
        user.id,
        user_display_name(user),
    )

    date, records = get_today_records(update.effective_chat.id)

    await update.message.reply_text(
        f"🟢 入款成功\n\n"
        f"{person}　{money(amount)}\n\n"
        f"{build_today_text(date, records)}"
    )


async def expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    if len(context.args) != 2:
        await update.message.reply_text("格式：/expense 姓名 金额")
        return

    person = context.args[0]

    try:
        amount = float(context.args[1])
    except ValueError:
        await update.message.reply_text("金额只能输入数字")
        return

    user = update.effective_user

    add_record(
        update.effective_chat.id,
        "出款",
        person,
        amount,
        user.id,
        user_display_name(user),
    )

    date, records = get_today_records(update.effective_chat.id)

    await update.message.reply_text(
        f"🔴 出款成功\n\n"
        f"{person}　{money(amount)}\n\n"
        f"{build_today_text(date, records)}"
    )


async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    date, records = get_today_records(update.effective_chat.id)
    await update.message.reply_text(build_today_text(date, records))


async def list_records(update: Update, context: ContextTypes.DEFAULT_TYPE):
    date, records = get_today_records(update.effective_chat.id)
    await update.message.reply_text(build_list_text(date, records))


async def manage_records(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    date, records = get_today_records(update.effective_chat.id)
    await update.message.reply_text(build_manage_list_text(date, records))


async def user_stat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text("格式：/user 姓名")
        return

    target = context.args[0]
    _, records = get_today_records(update.effective_chat.id)
    rows = [r for r in records if r[2] == target]

    incomes = [r for r in rows if r[1] == "入款"]
    expenses = [r for r in rows if r[1] == "出款"]

    income_total = sum(r[3] for r in incomes)
    expense_total = sum(r[3] for r in expenses)

    await update.message.reply_text(
        f"👤 {target}\n\n"
        f"🟢 入款：{len(incomes)}笔｜{money(income_total)}\n"
        f"🔴 出款：{len(expenses)}笔｜{money(expense_total)}\n"
        f"💰 结余：{money(income_total - expense_total)}"
    )


async def delete_record(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    if len(context.args) != 1:
        await update.message.reply_text("格式：/delete 编号")
        return

    try:
        record_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("编号只能输入数字")
        return

    user = update.effective_user

    row = db_delete_record(
        update.effective_chat.id,
        record_id,
        user.id,
        user_display_name(user),
    )

    if not row:
        await update.message.reply_text("找不到这条记录")
        return

    date, records = get_today_records(update.effective_chat.id)

    await update.message.reply_text(
        f"✅ 删除成功\n\n"
        f"{row[2]}　{money(row[3])}\n\n"
        f"{build_today_text(date, records)}"
    )


async def edit_record(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    if len(context.args) != 3:
        await update.message.reply_text("格式：/edit 编号 姓名 金额")
        return

    try:
        record_id = int(context.args[0])
        amount = float(context.args[2])
    except ValueError:
        await update.message.reply_text("编号和金额只能输入数字")
        return

    person = context.args[1]
    user = update.effective_user

    old = db_edit_record(
        update.effective_chat.id,
        record_id,
        person,
        amount,
        user.id,
        user_display_name(user),
    )

    if not old:
        await update.message.reply_text("找不到这条记录")
        return

    date, records = get_today_records(update.effective_chat.id)

    await update.message.reply_text(
        f"✅ 修改成功\n\n"
        f"{person}　{money(amount)}\n\n"
        f"{build_today_text(date, records)}"
    )


async def export(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    date, records = get_today_records(update.effective_chat.id)

    if not records:
        await update.message.reply_text("今日暂无记录")
        return

    filename = export_records_to_excel(date, records)

    await update.message.reply_document(
        document=InputFile(filename),
        caption=f"📤 今日明细｜{date}",
    )


async def backup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_admin(update):
        return

    Path("backups").mkdir(exist_ok=True)
    time, _ = now_info()
    stamp = time.replace("-", "").replace(":", "").replace(" ", "_")
    backup_file = f"backups/jizhang_backup_{stamp}.db"

    shutil.copy(DB_PATH, backup_file)

    await update.message.reply_document(
        document=InputFile(backup_file),
        caption="✅ 数据库备份完成",
    )


async def logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = get_logs_today(update.effective_chat.id)

    if not rows:
        await update.message.reply_text("今日暂无操作日志")
        return

    text = "📝 操作日志\n\n"

    for action, detail, operator_name, time in rows:
        short_time = time.split(" ")[1][:5]
        text += f"{short_time}｜{operator_name}｜{action}｜{detail}\n"

    await update.message.reply_text(text.strip())


async def add_admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_super_admin(user.id):
        await update.message.reply_text("❌ 只有超级管理员可以操作")
        return

    if len(context.args) != 1:
        await update.message.reply_text("格式：/addadmin 数字ID")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID 只能输入数字")
        return

    add_admin(update.effective_chat.id, target_id, "", f"管理员{target_id}", user.id)

    await update.message.reply_text(f"✅ 已新增管理员\n\n{target_id}")


async def del_admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not is_super_admin(user.id):
        await update.message.reply_text("❌ 只有超级管理员可以操作")
        return

    if len(context.args) != 1:
        await update.message.reply_text("格式：/deladmin 数字ID")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID 只能输入数字")
        return

    ok = remove_admin(update.effective_chat.id, target_id)

    await update.message.reply_text("✅ 已移除管理员" if ok else "没有找到这个管理员")


async def admins_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = list_admins(update.effective_chat.id)

    text = "👮 管理员\n\n"

    text += "超级管理员：\n"
    text += "\n".join(str(x) for x in SUPER_ADMIN_IDS) if SUPER_ADMIN_IDS else "暂无"

    text += "\n\n群管理员：\n"
    if rows:
        for user_id, _, name, added_time in rows:
            text += f"{user_id}\n"
    else:
        text += "暂无"

    await update.message.reply_text(text.strip())
