import math
import logging
import pandas as pd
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
# (Здесь позже появятся функции: simple_search, search_phone_numbers, search_transfers_to_individuals)
