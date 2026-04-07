'''
Задание 2. Конфигурационный менеджер
Создайте конфигурационный файл config.json с параметрами:
{
"database": "mydb",
"host": "localhost",
"port": 5432,
"use_ssl": false
}
Напишите программу:
- загружающую конфигурацию из файла;
- позволяющую пользователю изменить любой параметр через командную строку;
- сохраняющую изменения в файл;
- создающую файл по умолчанию, если он отсутствует;
- проверяющую корректность вводимых значений (например, порт должен быть числом от 1 до 65535);
- обрабатывающей ошибки JSON и файловые ошибки.
'''

import json
import os
import sys

DEFAULT_CONFIG = {
    "database": "mydb",
    "host": "localhost",
    "port": 5432,
    "use_ssl": False
}

CONFIG_FILE = "config.json"


def load_config():
    if not os.path.exists(CONFIG_FILE):
        print(f"Файл {CONFIG_FILE} не найден. Создаю файл по умолчанию...")
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
        return config
    except json.JSONDecodeError as e:
        print(f"[ОШИБКА] Некорректный формат JSON: {e}")
        print("Создаю файл с конфигурацией по умолчанию...")
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    except PermissionError as e:
        print(f"[ОШИБКА] Нет прав на чтение файла: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[ОШИБКА] Произошла ошибка при загрузке: {e}")
        sys.exit(1)


def save_config(config):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        print(f"[УСПЕХ] Конфигурация сохранена в {CONFIG_FILE}")
        return True
    except PermissionError as e:
        print(f"[ОШИБКА] Нет прав на запись в файл: {e}")
        return False
    except Exception as e:
        print(f"[ОШИБКА] Произошла ошибка при сохранении: {e}")
        return False


def validate_parameter(key, value):
    if key == "port":
        try:
            port = int(value)
            if 1 <= port <= 65535:
                return port
            else:
                print(f"[ОШИБКА] Порт должен быть от 1 до 65535. Получено: {port}")
                return None
        except ValueError:
            print(f"[ОШИБКА] Порт должен быть числом. Получено: {value}")
            return None
    elif key == "use_ssl":
        if isinstance(value, bool):
            return value
        if value.lower() in ("true", "1", "yes"):
            return True
        elif value.lower() in ("false", "0", "no"):
            return False
        else:
            print(f"[ОШИБКА] use_ssl должен быть true/false. Получено: {value}")
            return None
    elif key == "database":
        if isinstance(value, str) and len(value) > 0:
            return value
        else:
            print(f"[ОШИБКА] Имя базы данных не может быть пустым")
            return None
    elif key == "host":
        if isinstance(value, str) and len(value) > 0:
            return value
        else:
            print(f"[ОШИБКА] Хост не может быть пустым")
            return None
    else:
        print(f"[ОШИБКА] Неизвестный параметр: {key}")
        return None


def show_config(config):
    print("\nТекущая конфигурация:")
    for key, value in config.items():
        print(f"  {key}: {value}")


def interactive_mode(config):
    while True:
        print("\nМеню:")
        print("1. Показать конфигурацию")
        print("2. Изменить параметр")
        print("3. Сохранить и выйти")
        print("4. Выйти без сохранения")

        choice = input("\nВыберите действие (1-4): ").strip()

        if choice == "1":
            show_config(config)

        elif choice == "2":
            key = input("Введите имя параметра (database/host/port/use_ssl): ").strip()
            if key not in config:
                print(f"[ОШИБКА] Параметр '{key}' не существует")
                continue

            value = input(f"Введите новое значение для '{key}': ").strip()
            validated_value = validate_parameter(key, value)

            if validated_value is not None:
                config[key] = validated_value
                print(f"[УСПЕХ] Параметр '{key}' изменён на '{validated_value}'")

        elif choice == "3":
            if save_config(config):
                print("Выход из программы...")
                break
            else:
                print("Не удалось сохранить. Попробуйте ещё раз.")

        elif choice == "4":
            print("Выход без сохранения изменений...")
            break

        else:
            print("[ОШИБКА] Неверный выбор. Введите число от 1 до 4")


def command_line_mode(config, key, value):
    if key not in config:
        print(f"[ОШИБКА] Параметр '{key}' не существует")
        print("Доступные параметры:", ", ".join(config.keys()))
        return False

    validated_value = validate_parameter(key, value)
    if validated_value is None:
        return False

    config[key] = validated_value
    print(f"[УСПЕХ] Параметр '{key}' изменён на '{validated_value}'")

    if save_config(config):
        return True
    return False


def main():
    print("Конфигурационный менеджер")

    config = load_config()

    if len(sys.argv) == 3:
        key = sys.argv[1]
        value = sys.argv[2]
        command_line_mode(config, key, value)
    elif len(sys.argv) == 1:
        interactive_mode(config)
    else:
        print("[ОШИБКА] Неверное количество аргументов")
        print("Использование:")
        print("  python config_manager.py                    - интерактивный режим")
        print("  python config_manager.py <параметр> <значение> - режим командной строки")
        print("Доступные параметры:", ", ".join(DEFAULT_CONFIG.keys()))


if __name__ == "__main__":
    main()