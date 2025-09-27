import gspread
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from gspread import Worksheet
from oauth2client.service_account import ServiceAccountCredentials
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log
from typing import List, Dict, Any
import logging

from bot.helpers.custom_logger import CustomLogger
from gspread.exceptions import APIError

from bot.initial import settings

# Настройка логгера для tenacity (опционально)
logging.getLogger("tenacity").setLevel(logging.WARNING)


def retry_on_rate_limit(max_tries: int = 3, max_wait: int = 10):
    """
    Декоратор для повторных попыток при ошибках API (например, rate limit).
    """
    return retry(
        retry=retry_if_exception_type(APIError),
        stop=stop_after_attempt(max_tries),
        wait=wait_exponential(multiplier=1, max=max_wait),
        reraise=True,
        before_sleep=before_sleep_log(logging.getLogger("tenacity"), logging.WARNING)
    )


class GoogleSheetsService:
    def __init__(self, spreadsheet_id: str):
        """
        Инициализация подключения к Google Sheets.
        :param spreadsheet_id: ID таблицы из URL (https://docs.google.com/spreadsheets/d/<ID>/edit)
        """
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        credentials = ServiceAccountCredentials.from_json_keyfile_name(settings.GOOGLE_CREDENTIALS_FILE, scope)
        gc = gspread.authorize(credentials)

        creds = Credentials.from_service_account_file(settings.GOOGLE_CREDENTIALS_FILE, scopes=scope)
        self.service = build('sheets', 'v4', credentials=creds)

        self.spreadsheet_id = spreadsheet_id
        self.sheet = gc.open_by_key(spreadsheet_id)
        self.logger = CustomLogger('googlesheet', log_to_console=False, log_to_file=True)

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _get_worksheet(self, sheet_name: str) -> gspread.Worksheet:
        return self.sheet.worksheet(sheet_name)

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _add_worksheet(self, title: str, rows: int, cols: int) -> gspread.Worksheet:
        return self.sheet.add_worksheet(title=title, rows=rows, cols=cols)

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _append_row(self, worksheet: gspread.Worksheet, row: List[Any]):
        worksheet.append_row(row)

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _append_rows(self, worksheet: gspread.Worksheet, rows: List[List[Any]]):
        worksheet.append_rows(rows)

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _get_all_records(self, worksheet: gspread.Worksheet) -> List[Dict]:
        return worksheet.get_all_records()

    @retry_on_rate_limit(max_tries=3, max_wait=10)
    def _delete_rows(self, worksheet: gspread.Worksheet, start_index: int, end_index: int = None):
        if end_index is None:
            worksheet.delete_rows(start_index)
        else:
            num_rows = end_index - start_index + 1
            worksheet.delete_rows(start_index, num_rows)

    # === ОСНОВНЫЕ МЕТОДЫ ===

    def get_sheet(self, sheet_name: str) -> gspread.Worksheet:
        return self._get_worksheet(sheet_name)

    def check_and_create_sheet(self, sheet_name: str, headers: List[str]) -> bool:
        """Проверяет существование листа и создаёт его с заголовками, если не существует."""
        try:
            self.get_sheet(sheet_name)
            return True
        except gspread.exceptions.WorksheetNotFound:
            try:
                sheet = self._add_worksheet(sheet_name, "100", "20")
                self._append_row(sheet, headers)
                return True
            except Exception as e:
                self.logger.error(f"Ошибка при создании листа '{sheet_name}': {e}")
                return False
        except Exception as e:
            self.logger.error(f"Неожиданная ошибка при проверке листа '{sheet_name}': {e}")
            return False

    def save_data(self, sheet: Worksheet, data: Dict[str, Any]) -> bool:
        header_row = sheet.row_values(1)
        row = [str(data.get(key, '')) for key in header_row]
        self._append_row(sheet, row)
        return True

    def get_current_data_dict(self, sheet: Worksheet) -> List[Dict]:
        records = self._get_all_records(sheet)
        return records

    def get_current_data_list(self, sheet: Worksheet) -> List[List]:
        return sheet.get_all_values()

    def delete_row_by_index(self, sheet: Worksheet, row_index: int) -> bool:
        self._delete_rows(sheet, row_index)
        return True

    def append_data_to_sheet(self, sheet: Worksheet, data: List[Any]) -> bool:
        self._append_row(sheet, data)
        return True

    def append_multiple_rows_to_sheet(self, sheet: Worksheet, data: List[List[Any]], batch_size: int = 100) -> bool:
        if not data:
            return True

        for i in range(0, len(data), batch_size):
            chunk = data[i:i + batch_size]
            self._append_rows(sheet, chunk)
        return True

    def delete_range_of_rows(self, sheet: Worksheet, start_row: int, end_row: int) -> bool:
        self._delete_rows(sheet, start_row, end_row)
        return True


    def clean_table(self, clear_range):
        self.service.spreadsheets().values().clear(
            spreadsheetId=self.spreadsheet_id,
            range=clear_range
        ).execute()