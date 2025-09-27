from bot.initial import settings
from bot.services.google_sheet_service import GoogleSheetsService


class WordsStorageService:
    def __init__(self):
        self.sheet_service = GoogleSheetsService(settings.GOOGLE_SHEET_ID)
        self.sheet = self.sheet_service.get_sheet("Words")

    def get_words(self) -> dict:
        result = {}
        rows = self.sheet_service.get_current_data_list(self.sheet)

        for row_values in rows:
            word, translations = self._split_row(row_values)
            if word:
                result[word] = translations

        return result

    def save_words_dict(self, words_dict: dict):
        rows = [[word] + translations for word, translations in words_dict.items()]
        if rows:
            self.sheet_service.clean_table("A1:Z")
            self.sheet_service.append_multiple_rows_to_sheet(self.sheet, rows)


    def _split_row(self, row_values) -> tuple:
        values = [v.strip() for v in row_values if v.strip()]

        if len(values) < 2:
            return None, None

        word = values[0]
        translations = values[1:]
        return word, translations
