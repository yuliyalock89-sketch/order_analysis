from pathlib import Path

# Корневая папка проекта
BASE_DIR = Path(__file__).resolve().parent

# Папки для входных данных, отчётов и логов
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Имена выходных файлов
REPORT_FILENAME = "summary_report.csv"
ERROR_LOG_FILENAME = "errors.log"

# Параметры фильтрации и валидации данных
TARGET_STATUS = "Delivered"
REQUIRED_COLUMNS = {"order_id", "status", "total_amount"}

REQUIRED_COLUMNS = {
    "order_id",
    "person_id",
    "order_date",
    "status",
    "total_amount",
    "currency",
    "payment_method",
    "shipping_method",
    "notes",
}
