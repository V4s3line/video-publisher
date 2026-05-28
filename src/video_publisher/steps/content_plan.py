"""Читает темы из Google Sheets. Колонки: A=тема, B=статус, C=тезисы."""
import json
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
STATUS_COL = 1   # колонка B (0-based)
PENDING = "pending"
IN_PROGRESS = "in_progress"


def get_pending_topic(sheets_id: str, credentials_json: str) -> dict | None:
    """Возвращает первую строку со статусом 'pending' или None."""
    creds = Credentials.from_service_account_file(credentials_json, scopes=SCOPES)
    service = build("sheets", "v4", credentials=creds)
    sheet = service.spreadsheets()

    result = sheet.values().get(spreadsheetId=sheets_id, range="A2:C200").execute()
    rows = result.get("values", [])

    for i, row in enumerate(rows):
        if len(row) < 2:
            continue
        topic = row[0].strip()
        status = row[1].strip().lower() if len(row) > 1 else ""
        notes = row[2].strip() if len(row) > 2 else ""
        if status == PENDING and topic:
            row_number = i + 2  # 1-based + header
            _mark_in_progress(sheet, sheets_id, row_number)
            return {"topic": topic, "notes": notes, "row": row_number}

    return None


def mark_published(sheets_id: str, credentials_json: str, row: int, youtube_url: str):
    creds = Credentials.from_service_account_file(credentials_json, scopes=SCOPES)
    service = build("sheets", "v4", credentials=creds)
    service.spreadsheets().values().update(
        spreadsheetId=sheets_id,
        range=f"B{row}:C{row}",
        valueInputOption="RAW",
        body={"values": [["published", youtube_url]]},
    ).execute()


def mark_failed(sheets_id: str, credentials_json: str, row: int, reason: str):
    creds = Credentials.from_service_account_file(credentials_json, scopes=SCOPES)
    service = build("sheets", "v4", credentials=creds)
    service.spreadsheets().values().update(
        spreadsheetId=sheets_id,
        range=f"B{row}:C{row}",
        valueInputOption="RAW",
        body={"values": [["failed", reason]]},
    ).execute()


def _mark_in_progress(sheet, sheets_id: str, row: int):
    sheet.values().update(
        spreadsheetId=sheets_id,
        range=f"B{row}",
        valueInputOption="RAW",
        body={"values": [[IN_PROGRESS]]},
    ).execute()
