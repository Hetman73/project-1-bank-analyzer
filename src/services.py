import math
import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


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

        # 1. Фильтруем по статусу
        if str(status).strip() != "OK":
            continue

        # 2. Фильтруем по месяцу (YYYY-MM)
        try:
            parsed_date = datetime.strptime(str(date_str), '%d.%m.%Y %H:%M:%S')
        except ValueError:
            try:
                parsed_date = datetime.strptime(str(date_str), '%d.%m.%Y')
            except ValueError:
                continue  # Если не смогли распарсить, пропускаем строку

        if parsed_date.strftime('%Y-%m') != month:
            continue

        # 3. Наша математика (округляем вверх)
        if amount > 0:
            rounded_amount = math.ceil(amount / limit) * limit
            difference = rounded_amount - amount
            total_kopilka += difference

    logger.info(f"Рассчитана Инвесткопилка за {month}. Итог: {round(total_kopilka, 2)}")
    return round(total_kopilka, 2)