'''
Задание 1. Резервное копирование с проверкой
Напишите скрипт для резервного копирования:
- запросите у пользователя путь к исходному файлу и папку для сохранения копии;
- проверьте существование исходного файла и доступность папки назначения;
- создайте копию файла с добавлением даты и времени в имя (например, file_2023-10-10_14-30-00_backup.txt);
- выведите сообщение об успешном копировании или ошибке;
- обработайте все возможные ошибки (файл не найден, нет прав доступа и т. д.).
'''

import os
import shutil
from datetime import datetime

def create_backup():
    print("Резервное копирование с проверкой")

    try:
        source_path = input("Введите полный путь к исходному файлу: ").strip()
        dest_folder = input("Введите полный путь к папке для сохранения копии: ").strip()

        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Исходный файл не найден: {source_path}")

        if not os.path.isfile(source_path):
            raise IsADirectoryError(f"Указанный путь является папкой, а не файлом: {source_path}")

        if not os.path.exists(dest_folder):
            raise NotADirectoryError(f"Папка назначения не существует: {dest_folder}")

        if not os.path.isdir(dest_folder):
            raise NotADirectoryError(f"Путь назначения не является папкой: {dest_folder}")

        if not os.access(dest_folder, os.W_OK):
            raise PermissionError(f"Нет прав на запись в папку назначения: {dest_folder}")

        file_name = os.path.basename(source_path)
        name, ext = os.path.splitext(file_name)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        new_file_name = f"{name}_{timestamp}_backup{ext}"
        dest_path = os.path.join(dest_folder, new_file_name)

        shutil.copy2(source_path, dest_path)

        print("\n[УСПЕХ] Резервная копия успешно создана!")
        print(f"Путь к копии: {dest_path}")

    except FileNotFoundError as e:
        print(f"\n[ОШИБКА] Файл не найден: {e}")
    except PermissionError as e:
        print(f"\n[ОШИБКА] Нет прав доступа: {e}")
    except NotADirectoryError as e:
        print(f"\n[ОШИБКА] Проблема с путем папки: {e}")
    except IsADirectoryError as e:
        print(f"\n[ОШИБКА] Ошибка типа пути: {e}")
    except shutil.SameFileError as e:
        print(f"\n[ОШИБКА] Нельзя скопировать файл сам в себя: {e}")
    except Exception as e:
        print(f"\n[ОШИБКА] Произошла непредвиденная ошибка: {e}")

if __name__ == "__main__":
    create_backup()