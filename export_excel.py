from openpyxl import Workbook

from database import SessionLocal
from models import RequestHistory


def export_history():

    db = SessionLocal()

    rows = db.query(RequestHistory).all()

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "History"

    sheet.append([
        "ID",
        "Filename",
        "Ships Count",
        "Process Time"
    ])

    for row in rows:

        sheet.append([
            row.id,
            row.filename,
            row.ships_count,
            row.process_time
        ])

    workbook.save("report.xlsx")

    db.close()
