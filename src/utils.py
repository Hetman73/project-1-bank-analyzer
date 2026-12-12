import pandas as pd
import json
import logging

# Настраиваем базовое логирование (чтобы видеть, что происходит)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def load_transactions(file_path: str = "data/operations.xlsx") -> pd.DataFrame:
    """
    Загружает данные о транзакциях из Excel файла.

    :param file_path: Путь к файлу Excel.
    :return: DataFrame с транзакциями. Если файл не найден, возвращает пустой DataFrame.
    """
    try:
        df = pd.read_excel(file_path)
        logging.info(f"Данные успешно загружены из {file_path}. Всего строк: {len(df)}")
        return df
    except FileNotFoundError:
        logging.error(f"Файл не найден: {file_path}")
        return pd.DataFrame()
    except Exception as e:
        logging.error(f"Ошибка при чтении файла: {e}")
        return pd.DataFrame()


def load_user_settings(file_path: str = "user_settings.json") -> dict:
    """
    Загружает настройки пользователя из JSON файла.

    :param file_path: Путь к файлу настроек.
    :return: Словарь с настройками.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            settings = json.load(f)
            logging.info("Настройки пользователя успешно загружены.")
            return settings
    except FileNotFoundError:
        logging.warning(f"Файл настроек {file_path} не найден. Используются настройки по умолчанию.")
        return {}
    except json.JSONDecodeError:
        logging.error(f"Ошибка формата JSON в файле {file_path}.")
        return {}




""" Команда запуска функции def load_transactions(file_path: str = "data/operations.xlsx") -> pd.DataFrame:
     из командной строки для вывода наименования колонок в загружаемом файле (онижи ключи в DataFrame),
     и пять первых строк из файла, для понимания структуры файла трнзакций (с чем мы работаем):
     python -c "import pandas as pd; df = pd.read_excel('data/operations.xlsx'); 
     print('Колонки:', df.columns.tolist());print('\nПервые 5 строк:'); print(df.head())" """


""" Команда запуска функции def load_user_settings(file_path: str = "user_settings.json") -> dict:
     из командной строки для вывода: она прочитает "user_settings.json" и вернет словарь {'rounding_step': 50}.:
     python -c "from src.utils import load_user_settings; settings = load_user_settings(); print('Настройки:', 
     settings); print('Шаг округления:', settings.get('rounding_step'))" """