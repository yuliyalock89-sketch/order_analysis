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
        # Читаем csv файл
        df = pd.read_csv(file_path)

        # Если таблица пустая, то вызываем ошибку
        if df.empty:
            raise ValueError("Файл пустой")

        # Проверяем, все ли колонки на месте
        missing_columns = []
        for col in config.REQUIRED_COLUMNS:
            if col not in df.columns:
                missing_columns.append(col)

        if len(missing_columns) > 0:
            raise ValueError(f"Не хватает колонок: {', '.join(missing_columns)}")

        # Пробуем превратить колонку с суммой в числа
        converted_amounts = pd.to_numeric(df[config.AMOUNT_COLUMN], errors="coerce")

        # Считаем, сколько ячеек не получилось преобразовать в число
        bad_values_count = converted_amounts.isna().sum()

        # Если есть хотя бы одна нечисловая сумма, то файл уходит в ошибку
        if bad_values_count > 0:
            raise ValueError(
                f"В колонке {config.AMOUNT_COLUMN} найдены нечисловые значения ({bad_values_count} шт.)"
            )

        df[config.AMOUNT_COLUMN] = converted_amounts
        return df

    def _calculate_metrics(self, file_name, df):
        # Берём только заказы со статусом Delivered
        delivered = df[df[config.STATUS_COLUMN] == config.TARGET_STATUS]

        orders_count = len(delivered)

        if orders_count > 0:
            total_revenue = round(float(delivered[config.AMOUNT_COLUMN].sum()), 2)
            average_check = round(float(delivered[config.AMOUNT_COLUMN].mean()), 2)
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

        # Находим все csv файлы в папке data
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
