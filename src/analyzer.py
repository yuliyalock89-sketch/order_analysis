from datetime import datetime
from pathlib import Path
import pandas as pd

import config


class OrderAnalyzer:
    def __init__(
        self,
        data_dir=config.DATA_DIR,
        reports_dir=config.REPORTS_DIR,
        logs_dir=config.LOGS_DIR,
    ):
        self.data_dir = Path(data_dir)
        self.reports_dir = Path(reports_dir)
        self.logs_dir = Path(logs_dir)

        self.results = []
        self.processed_count = 0
        self.error_count = 0

    def _write_error_log(self, file_name, error_text):
        log_file_path = self.logs_dir / config.ERROR_LOG_FILENAME

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"[{now}] Ошибка в файле {file_name}: {error_text}\n"

        with open(log_file_path, "a", encoding="utf-8") as file:
            file.write(message)

    def _read_and_check_file(self, file_path):
        # Читаем файл
        df = pd.read_csv(file_path)

        # Проверяем, что таблица не пустая
        if df.empty:
            raise ValueError("Файл пустой")

        # Проверяем все ли нужные колонки есть в файле
        missing_columns = []
        for col in config.REQUIRED_COLUMNS:
            if col not in df.columns:
                missing_columns.append(col)

        if len(missing_columns) > 0:
            raise ValueError(f"Не хватает колонок: {', '.join(missing_columns)}")

        # Переводим суммы в числа
        df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")

        # Если ни одной цифры нет — файл испорчен
        if df["total_amount"].isna().all():
            raise ValueError("В колонке total_amount нет чисел")

        return df

    def _calculate_metrics(self, file_name, df):
        # Оставляем только доставленные заказы и убираем строки с пустой суммой
        delivered = df[df["status"] == config.TARGET_STATUS]
        delivered = delivered.dropna(subset=["total_amount"])

        orders_count = len(delivered)

        if orders_count > 0:
            total_revenue = round(float(delivered["total_amount"].sum()), 2)
            average_check = round(float(delivered["total_amount"].mean()), 2)
        else:
            total_revenue = 0.0
            average_check = 0.0

        return {
            "file_name": file_name,
            "delivered_orders_count": orders_count,
            "total_revenue": total_revenue,
            "average_check": average_check,
        }

    def process_all_files(self):
        self.results = []
        self.processed_count = 0
        self.error_count = 0

        if not self.data_dir.exists():
            self._write_error_log("нет файла", "Папка data не найдена")
            return

        # Собираем все csv файлы из папки data
        csv_files = sorted(self.data_dir.glob("*.csv"))

        for file_path in csv_files:
            try:
                df = self._read_and_check_file(file_path)
                metrics = self._calculate_metrics(file_path.name, df)
                self.results.append(metrics)
                self.processed_count += 1
            except Exception as error:
                self.error_count += 1
                self._write_error_log(file_path.name, str(error))

    def save_report(self):
        report_path = self.reports_dir / config.REPORT_FILENAME

        columns = [
            "file_name",
            "delivered_orders_count",
            "total_revenue",
            "average_check",
        ]
        report_df = pd.DataFrame(self.results, columns=columns)
        report_df.to_csv(report_path, index=False, encoding="utf-8")

        return report_path
