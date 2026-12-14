"""Модуль отчётов по транзакциям.

Содержит:
- декоратор save_report (без параметра и с параметром);
- spending_by_category — траты по категории за последние 3 месяца.

Колонки входного DataFrame (подтверждены по data/operations.xlsx):
    'Дата операции', 'Сумма операции', 'Категория'.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional

import pandas as pd

logger = logging.getLogger(__name__)

# Папка для сохранения отчётов по умолчанию
REPORTS_DIR = Path("data") / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Имена колонок во входном DataFrame (см. data/operations.xlsx)
COL_DATE = "Дата операции"
COL_AMOUNT = "Сумма операции"
COL_CATEGORY = "Категория"


# ---------------------------------------------------------------------------
# Декоратор save_report
# ---------------------------------------------------------------------------
def save_report(filename: Optional[str] = None) -> Callable:
    """Декоратор для функций-отчётов.

    Использование:
        @save_report                       # имя по умолчанию
        @save_report(filename="my.json")   # своё имя файла

    Сохраняет возвращаемое значение функции в JSON в data/reports/.
    Поддерживает DataFrame, dict, list.
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = func(*args, **kwargs)

            name = filename or f"{func.__name__}_{datetime.now():%Y%m%d_%H%M%S}.json"
            if not name.endswith(".json"):
                name += ".json"
            path = REPORTS_DIR / name

            if isinstance(result, pd.DataFrame):
                payload = result.to_dict(orient="records")
            elif isinstance(result, (dict, list)):
                payload = result
            else:
                payload = {"result": str(result)}

            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2, default=str)

            logger.info("Отчёт сохранён: %s", path)
            return result

        return wrapper

    # Поддержка @save_report без скобок
    if callable(filename):
        func, filename = filename, None
        return decorator(func)

    return decorator


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def _parse_date(date: Optional[str]) -> datetime:
    """Возвращает datetime из строки YYYY-MM-DD или текущую дату."""
    if date is None:
        return datetime.now()
    return datetime.strptime(date, "%Y-%m-%d")


def _filter_last_three_months(df: pd.DataFrame, end_date: datetime) -> pd.DataFrame:
    """Оставляет транзакции за последние 3 месяца до end_date (включительно)."""
    start_date = end_date - timedelta(days=90)
    df = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df[COL_DATE]):
        # В выгрузке дата в формате DD.MM.YYYY HH:MM:SS — dayfirst=True
        df[COL_DATE] = pd.to_datetime(df[COL_DATE], dayfirst=True, errors="coerce")
    mask = (df[COL_DATE] >= start_date) & (df[COL_DATE] <= end_date)
    return df.loc[mask]


# ---------------------------------------------------------------------------
# Отчёт. Траты по категории
# ---------------------------------------------------------------------------
@save_report
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> pd.DataFrame:
    """Траты по заданной категории за последние 3 месяца."""
    end_date = _parse_date(date)
    df = _filter_last_three_months(transactions, end_date)

    result = df[
        (df[COL_CATEGORY] == category) & (df[COL_AMOUNT] < 0)
    ].copy()
    result[COL_AMOUNT] = result[COL_AMOUNT].abs()

    logger.info(
        "spending_by_category(%s) за 3 мес. до %s: %d записей",
        category, end_date.date(), len(result),
    )
    return result



""" Пример запроса. Отчёт ищет данные за последние 3 месяца до текущей даты.
 # Супермаркеты 
python -m src.main report_cat "Супермаркеты" --date 2021-12-31

# Рестораны 
python -m src.main report_cat "Рестораны" --date 2021-12-31

# Магнит 
python -m src.main report_cat "Магнит" --date 2021-12-31

# Колхоз 
python -m src.main report_cat "Колхоз" --date 2021-12-31"""