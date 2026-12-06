import math
import logging
import pandas as pd
import re
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


# ==========================================
# БЛОК 1. ИНВЕСТКОПИЛКА (investment_bank)
# ==========================================

def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> float:
    """
    Считает сумму для Инвесткопилки за указанный месяц.

    :param month: Строка 'YYYY-MM' (например, '2021-12').
    :param transactions: Список словарей с транзакциями.
    :param limit: Шаг округления (10, 50, 100).
    :return: Общая сумма отложенных средств.
    """
    if limit not in (10, 50, 100):
        raise ValueError("Предел округления должен быть 10, 50 или 100.")

    total_kopilka = 0.0

    for transaction in transactions:
        date_str = transaction.get("Дата операции", "")
        amount = transaction.get("Сумма операции", 0)
        status = transaction.get("Статус", "")

        if str(status).strip() != "OK":
            continue

        try:
            parsed_date = datetime.strptime(str(date_str), '%d.%m.%Y %H:%M:%S')
        except ValueError:
            try:
                parsed_date = datetime.strptime(str(date_str), '%d.%m.%Y')
            except ValueError:
                continue

        if parsed_date.strftime('%Y-%m') != month:
            continue

        if amount > 0:
            rounded_amount = math.ceil(amount / limit) * limit
            difference = rounded_amount - amount
            total_kopilka += difference

    logger.info(f"Рассчитана Инвесткопилка за {month}. Итог: {round(total_kopilka, 2)}")
    return round(total_kopilka, 2)


# ==========================================
# БЛОК 2. ВЫГОДНЫЕ КАТЕГОРИИ КЕШБЭКА (get_cashback_categories)
# ==========================================

def get_cashback_categories(data: pd.DataFrame, year: int, month: int) -> dict:
    """
    Анализирует выгодность категорий для повышенного кешбэка за указанный месяц.
    """
    df = data.copy()
    if not pd.api.types.is_datetime64_any_dtype(df['Дата операции']):
        df['Дата операции'] = pd.to_datetime(
            df['Дата операции'], format='%d.%m.%Y %H:%M:%S', errors='coerce'
        )

    mask = (
            (df['Дата операции'].dt.year == year) &
            (df['Дата операции'].dt.month == month) &
            (df['Сумма операции'] > 0) &
            (df['Категория'] != 'Пополнения')
    )
    filtered_df = df[mask]

    if filtered_df.empty:
        logger.warning(f"Нет транзакций за {month:02d}.{year}")
        return {}

    grouped = filtered_df.groupby('Категория')['Сумма операции'].sum()

    # Считаем 1% кешбэка (как базовую ставку)
    cashback_dict = (grouped * 0.01).round(2).to_dict()

    # Сортируем по убыванию кешбэка
    sorted_cashback = dict(sorted(cashback_dict.items(), key=lambda item: item[1], reverse=True))

    logger.info(f"Рассчитан кешбэк за {month:02d}.{year}. Категорий: {len(sorted_cashback)}")
    return sorted_cashback

# ==========================================
# БЛОК 3. СЕРВИСЫ ПОИСКА (Простой поиск, Телефоны, Переводы)
# ==========================================

def simple_search(data: pd.DataFrame, search_string: str) -> list:
    """
    Ищет транзакции, содержащие строку в описании или категории.
    """
    if data.empty or not search_string:
        return []

    df = data.copy()

    # 1. Принудительно превращаем дату в datetime (если она еще не такая)
    if not pd.api.types.is_datetime64_any_dtype(df['Дата операции']):
        df['Дата операции'] = pd.to_datetime(
            df['Дата операции'], format='%d.%m.%Y %H:%M:%S', errors='coerce'
        )

    search_lower = search_string.lower()

    mask = (
            df['Описание'].astype(str).str.lower().str.contains(search_lower, na=False) |
            df['Категория'].astype(str).str.lower().str.contains(search_lower, na=False)
    )

    filtered_df = df[mask]

    if filtered_df.empty:
        logger.warning(f"По запросу '{search_string}' ничего не найдено.")
        return []

    result = []
    for _, row in filtered_df.iterrows():
        # 2. Теперь row['Дата операции'] — это datetime, и .strftime() сработает
        date_val = row['Дата операции']
        date_str = date_val.strftime('%d.%m.%Y') if pd.notnull(date_val) else ""

        result.append({
            "date": date_str,
            "amount": round(row['Сумма операции'], 2),
            "category": row['Категория'],
            "description": row['Описание']
        })

    logger.info(f"Поиск '{search_string}': найдено {len(result)} транзакций.")
    return result


def search_phone_numbers(data: pd.DataFrame) -> list:
    """
    Ищет транзакции, в описании которых есть мобильные номера.
    """
    if data.empty:
        return []

    df = data.copy()

    # 1. Регулярное выражение для мобильных номеров РФ:
    # Ищет +7 или 8, затем пробелы/скобки, и 10 цифр в любом формате
    # Примеры, которые оно поймает: +7 921 11-22-33, 8(921)1122333, +79211122333
    phone_pattern = re.compile(r'(\+7|8)[\s\-\(]*\d{3}[\s\-\)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}')

    result = []
    for _, row in df.iterrows():
        description = str(row['Описание'])

        # Если в описании найден номер телефона
        if phone_pattern.search(description):
            # Принудительно парсим дату (как мы делали в простом поиске)
            date_val = row['Дата операции']
            # Если дата - строка, парсим, если datetime - берем как есть
            if isinstance(date_val, str):
                try:
                    parsed_date = datetime.strptime(date_val, '%d.%m.%Y %H:%M:%S')
                except ValueError:
                    parsed_date = None
            else:
                parsed_date = date_val

            date_str = parsed_date.strftime('%d.%m.%Y') if parsed_date else ""

            result.append({
                "date": date_str,
                "amount": round(row['Сумма операции'], 2),
                "category": row['Категория'],
                "description": description
            })

    logger.info(f"Найдено транзакций с номерами телефонов: {len(result)}")
    return result


def search_transfers_to_individuals(data: pd.DataFrame) -> list:
    """
    Ищет транзакции, относящиеся к переводам физическим лицам.
    Критерии: категория 'Переводы', в описании есть имя и первая буква фамилии с точкой.
    """
    if data.empty:
        return []

    df = data.copy()

    # 1. Фильтруем по категории "Переводы"
    transfers_df = df[df['Категория'] == 'Переводы'].copy()

    if transfers_df.empty:
        logger.warning("Транзакций с категорией 'Переводы' не найдено.")
        return []

    # 2. Регулярное выражение: Имя (с заглавной буквы) + пробел + Заглавная буква + точка
    # \b[A-ZА-ЯЁ][a-zа-яё]+ — имя с заглавной буквы
    # \s+ — пробел
    # [A-ZА-ЯЁ]\. — первая буква фамилии и точка
    name_pattern = re.compile(r'\b[A-ZА-ЯЁ][a-zа-яё]+\s+[A-ZА-ЯЁ]\.')

    result = []
    for _, row in transfers_df.iterrows():
        description = str(row['Описание'])

        # Если в описании найдено имя и первая буква фамилии
        if name_pattern.search(description):
            date_val = row['Дата операции']
            if isinstance(date_val, str):
                try:
                    parsed_date = datetime.strptime(date_val, '%d.%m.%Y %H:%M:%S')
                except ValueError:
                    parsed_date = None
            else:
                parsed_date = date_val

            date_str = parsed_date.strftime('%d.%m.%Y') if parsed_date else ""

            result.append({
                "date": date_str,
                "amount": round(row['Сумма операции'], 2),
                "category": row['Категория'],
                "description": description
            })

    logger.info(f"Найдено переводов физлицам: {len(result)}")
    return result