from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font


def export_records_to_excel(date, records):
    Path("exports").mkdir(exist_ok=True)
    filename = Path("exports") / f"记账明细_{date}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "今日明细"

    ws.append(["编号", "类型", "姓名", "金额", "操作人", "时间"])

    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    for r in records:
        record_id, record_type, person, amount, operator_id, operator_name, time = r
        ws.append([record_id, record_type, person, amount, operator_name, time])

    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 10
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 16
    ws.column_dimensions["E"].width = 22
    ws.column_dimensions["F"].width = 22

    wb.save(filename)
    return str(filename)
