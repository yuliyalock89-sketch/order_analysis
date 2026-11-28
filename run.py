from src.analyzer import OrderAnalyzer


def main() -> None:
    analyzer = OrderAnalyzer()
    analyzer.process_all_files()
    analyzer.save_report()

    print(f"Успешно обработано файлов: {analyzer.processed_count}")
    print(f"Файлов с ошибками: {analyzer.error_count}")


if __name__ == "__main__":
    main()
