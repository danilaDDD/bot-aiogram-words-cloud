import logging

from bot.helpers.custom_logger import CustomLogger

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()          # Логирование в консоль
    ]
)

error_logger = CustomLogger(source="error", log_to_file=True, log_to_console=True)
info_logger = CustomLogger(source="info", log_to_file=True, log_to_console=True)