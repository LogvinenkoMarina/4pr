'''
Задание 3. Анализатор логов веб‑сервера
Напишите программу для анализа логов веб‑сервера (формат Apache):
- прочитайте файл логов (пример строки: 127.0.0.1 - - [10/Oct/2023:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326);
- извлеките: IP‑адрес, дату, метод запроса (GET, POST и т. д.), URL, код ответа (200, 404 и т. д.), размер ответа;
- подсчитайте: количество запросов по IP, количество запросов по коду ответа, общий объём переданных данных, количество уникальных URL;
- выведите статистику в структурированном формате (например, таблицы);
- создайте отчёт в файле log_analysis_report.txt;
- обработайте ошибки чтения файла и некорректные строки.
'''

import re
from collections import defaultdict
from datetime import datetime

LOG_FILE = "access.log"
REPORT_FILE = "log_analysis_report.txt"

# Обновлённый шаблон: теперь он корректно обрабатывает "--" после IP
LOG_PATTERN = re.compile(
    r'^(\d+\.\d+\.\d+\.\d+)\s+--\s+\[([^\]]+)\]\s+"(\w+)\s+([^\s]+)\s+[^"]+"\s+(\d+)\s+(\d+)'
)


def parse_log_line(line):
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None

    ip, date, method, url, status, size = match.groups()
    return {
        "ip": ip,
        "date": date,
        "method": method,
        "url": url,
        "status": int(status),
        "size": int(size)
    }

def read_log_file(filename):
    entries = []
    errors = []

    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                if not line.strip():
                    continue

                parsed = parse_log_line(line)
                if parsed:
                    entries.append(parsed)
                else:
                    errors.append(f"Строка {line_num}: некорректный формат")
    except FileNotFoundError:
        print(f"[ОШИБКА] Файл {filename} не найден")
        return None, None
    except PermissionError:
        print(f"[ОШИБКА] Нет прав на чтение файла {filename}")
        return None, None
    except Exception as e:
        print(f"[ОШИБКА] Произошла ошибка при чтении: {e}")
        return None, None

    return entries, errors

def analyze_logs(entries):
    stats = {
        "total_requests": len(entries),
        "ip_counts": defaultdict(int),
        "status_counts": defaultdict(int),
        "method_counts": defaultdict(int),
        "total_bytes": 0,
        "unique_urls": set()
    }

    for entry in entries:
        stats["ip_counts"][entry["ip"]] += 1
        stats["status_counts"][entry["status"]] += 1
        stats["method_counts"][entry["method"]] += 1
        stats["total_bytes"] += entry["size"]
        stats["unique_urls"].add(entry["url"])

    return stats

def format_bytes(bytes_count):
    if bytes_count >= 1024 * 1024:
        return f"{bytes_count / (1024 * 1024):.2f} MB"
    elif bytes_count >= 1024:
        return f"{bytes_count / 1024:.2f} KB"
    else:
        return f"{bytes_count} bytes"

def generate_report(stats, errors, output_file):
    report_lines = []

    report_lines.append("ОТЧЁТ ПО АНАЛИЗУ ЛОГОВ ВЕБ-СЕРВЕРА")
    report_lines.append(f"Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")

    report_lines.append("ОБЩАЯ СТАТИСТИКА")
    report_lines.append(f"Всего запросов: {stats['total_requests']}")
    report_lines.append(f"Уникальных URL: {len(stats['unique_urls'])}")
    report_lines.append(f"Общий объём данных: {format_bytes(stats['total_bytes'])}")
    report_lines.append("")

    report_lines.append("ЗАПРОСЫ ПО IP-АДРЕСАМ")
    report_lines.append(f"{'IP-адрес':<20} {'Количество':>10}")
    for ip, count in sorted(stats["ip_counts"].items(), key=lambda x: x[1], reverse=True):
        report_lines.append(f"{ip:<20} {count:>10}")
    report_lines.append("")

    report_lines.append("ЗАПРОСЫ ПО КОДАМ ОТВЕТА")
    report_lines.append(f"{'Код':<10} {'Количество':>10} {'Описание':>20}")
    status_descriptions = {
        200: "OK",
        301: "Redirect",
        302: "Found",
        400: "Bad Request",
        403: "Forbidden",
        404: "Not Found",
        500: "Server Error"
    }
    for status, count in sorted(stats["status_counts"].items()):
        desc = status_descriptions.get(status, "Unknown")
        report_lines.append(f"{status:<10} {count:>10} {desc:>20}")
    report_lines.append("")

    report_lines.append("ЗАПРОСЫ ПО МЕТОДАМ")
    report_lines.append(f"{'Метод':<10} {'Количество':>10}")
    for method, count in sorted(stats["method_counts"].items(), key=lambda x: x[1], reverse=True):
        report_lines.append(f"{method:<10} {count:>10}")
    report_lines.append("")

    report_lines.append("УНИКАЛЬНЫЕ URL")
    for url in sorted(stats["unique_urls"]):
        report_lines.append(f"  {url}")
    report_lines.append("")

    if errors:
        report_lines.append("ОШИБКИ ПРИ ЧТЕНИИ ЛОГОВ")
        for error in errors:
            report_lines.append(f"  {error}")
        report_lines.append("")

    report_lines.append("КОНЕЦ ОТЧЁТА")

    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))
        return True
    except PermissionError:
        print(f"[ОШИБКА] Нет прав на запись в файл {output_file}")
        return False
    except Exception as e:
        print(f"[ОШИБКА] Произошла ошибка при записи отчёта: {e}")
        return False

def print_console_report(stats, errors):
    print("\nОТЧЁТ ПО АНАЛИЗУ ЛОГОВ ВЕБ-СЕРВЕРА")

    print(f"\nВсего запросов: {stats['total_requests']}")
    print(f"Уникальных URL: {len(stats['unique_urls'])}")
    print(f"Общий объём данных: {format_bytes(stats['total_bytes'])}")

    print("\nЗапросы по IP:")
    print(f"{'IP-адрес':<20} {'Количество':>10}")
    for ip, count in sorted(stats["ip_counts"].items(), key=lambda x: x[1], reverse=True):
        print(f"{ip:<20} {count:>10}")

    print("\nЗапросы по кодам ответа:")
    print(f"{'Код':<10} {'Количество':>10}")
    for status, count in sorted(stats["status_counts"].items()):
        print(f"{status:<10} {count:>10}")

    print("\nЗапросы по методам:")
    print(f"{'Метод':<10} {'Количество':>10}")
    for method, count in sorted(stats["method_counts"].items(), key=lambda x: x[1], reverse=True):
        print(f"{method:<10} {count:>10}")

    if errors:
        print(f"\n[ПРЕДУПРЕЖДЕНИЕ] Найдено ошибок в логах: {len(errors)}")

def main():
    print("Анализатор логов веб-сервера")
    print(f"Чтение файла: {LOG_FILE}")

    entries, errors = read_log_file(LOG_FILE)

    if entries is None:
        return

    if not entries:
        print("[ОШИБКА] Не найдено корректных записей в логе")
        return

    print(f"Найдено записей: {len(entries)}")
    if errors:
        print(f"Найдено ошибок: {len(errors)}")

    stats = analyze_logs(entries)

    print_console_report(stats, errors)

    if generate_report(stats, errors, REPORT_FILE):
        print(f"\n[УСПЕХ] Отчёт сохранён в {REPORT_FILE}")
    else:
        print(f"\n[ОШИБКА] Не удалось сохранить отчёт")

if __name__ == "__main__":
    main()