from config import CURRENCY


def money(amount):
    return f"{CURRENCY}{amount:,.0f}"


def build_today_text(date, records):
    incomes = [r for r in records if r[1] == "入款"]
    expenses = [r for r in records if r[1] == "出款"]

    income_total = sum(r[3] for r in incomes)
    expense_total = sum(r[3] for r in expenses)
    balance = income_total - expense_total

    text = f"📊 今日统计（{date}）\n\n"
    text += f"🟢 入款：{len(incomes)}笔｜{money(income_total)}\n"
    text += f"🔴 出款：{len(expenses)}笔｜{money(expense_total)}\n"
    text += f"💰 结余：{money(balance)}\n\n"

    text += "━━━━━━━━━━━━\n\n"

    text += "🟢 入款\n"
    if incomes:
        for r in incomes:
            text += f"{r[2]}　{money(r[3])}\n"
    else:
        text += "暂无\n"

    text += "\n"

    text += "🔴 出款\n"
    if expenses:
        for r in expenses:
            text += f"{r[2]}　{money(r[3])}\n"
    else:
        text += "暂无\n"

    return text.strip()


def build_list_text(date, records):
    return build_today_text(date, records)


def build_manage_list_text(date, records):
    if not records:
        return "今日暂无记录"

    text = f"🧾 管理明细（{date}）\n\n"

    for r in records:
        record_id, record_type, person, amount, *_ = r
        icon = "🟢" if record_type == "入款" else "🔴"
        text += f"{icon} 编号{record_id}｜{person}｜{money(amount)}\n"

    return text.strip()
