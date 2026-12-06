import math


def calculate_kopilka_amount(amount: float, step: int) -> float:
    """
    Вычисляет, сколько денег уйдет в Инвесткопилку с одной покупки.

    :param amount: Сумма покупки (например, 1712.50)
    :param step: Шаг округления (10, 50 или 100)
    :return: Сумма для копилки (например, 37.50)
    """
    if step not in (10, 50, 100):
        raise ValueError("Шаг округления должен быть 10, 50 или 100.")

    if amount <= 0:
        return 0.0

    # Округляем вверх до кратного шага (например, 1712 -> 1750)
    # стандартная round округляет вниз, match.ceil вверх с обозначением "потолка"
    rounded_amount = math.ceil(amount / step) * step

    # Разница — это то, что идет в копилку
    difference = rounded_amount - amount

    # Округляем до 2 знаков (копеек), чтобы избежать ошибок float
    return round(difference, 2)


import pandas as pd
#from src.services import calculate_kopilka_amount  # или просто из того же файла


def calculate_total_kopilka(df: pd.DataFrame, step: int) -> float:
    """
    Проходит по всем транзакциям и считает общую сумму для Инвесткопилки.

    :param df: DataFrame с транзакциями.
    :param step: Шаг округления.
    :return: Общая сумма, которая уйдет в копилку.
    """
    if df.empty:
        return 0.0

    # 1. Фильтруем только успешные операции (Статус == 'OK')
    # На всякий случай приводим к строке и убираем пробелы
    df_ok = df[df['Статус'].astype(str).str.strip() == 'OK'].copy()

    # 2. Применяем нашу математику к каждой сумме операции
    # Используем lambda-функцию, чтобы передать step внутрь apply
    df_ok['Рассчитанная копилка'] = df_ok['Сумма операции'].apply(
        lambda x: calculate_kopilka_amount(x, step)
    )

    # 3. Суммируем все, что накопилось
    total = df_ok['Рассчитанная копилка'].sum()

    # Округляем итог до 2 знаков (на случай проблем с float)
    return round(total, 2)




















# from typing import List, Dict, Any
# from datetime import datetime
# import logging
#
# # Настраиваем логирование (если еще не настроено)
# logger = logging.getLogger(__name__)
#
#
# def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> float:
#     """
#     Считает сумму, которую удалось бы отложить в «Инвесткопилку».
#
#     :param month: Месяц в формате 'YYYY-MM' (например, '2021-12').
#     :param transactions: Список словарей с транзакциями.
#     :param limit: Шаг округления (10, 50 или 100).
#     :return: Итоговая сумма для копилки (округленная до 2 знаков).
#     """
#     total_saved = 0.0
#
#     # 1. Фильтруем транзакции: оставляем только нужный месяц и только расходы (сумма < 0)
#     # Используем filter и лямбда-функцию (элемент функционального программирования)
#     filtered_transactions = filter(
#         lambda t: t.get('Дата операции', '').startswith(month) and t.get('Сумма операции', 0) < 0,
#         transactions
#     )
#
#     # 2. Для каждой подходящей транзакции считаем разницу до округления
#     for transaction in filtered_transactions:
#         # Берем модуль суммы (убираем минус, чтобы работать с положительным числом)
#         amount = abs(transaction['Сумма операции'])
#
#         # Считаем, сколько не хватает до ближайшего кратного limit
#         # Например: 1712 % 50 = 12. Значит, до 1750 не хватает 38 рублей.
#         remainder = amount % limit
#
#         if remainder > 0:
#             saved = limit - remainder
#             total_saved += saved
#
#     # 3. Округляем итог до 2 знаков (копейки)
#     result = round(total_saved, 2)
#     logger.info(f"Инвесткопилка за {month} (шаг {limit}): {result} руб.")
#
#     return result