import json
import pandas as pd
import pytest

# Импортируем функцию и сам модуль (чтобы подменить папку сохранения)
import src.reports as reports_module
from src.reports import spending_by_category


@pytest.fixture
def sample_dataframe():
    """Создает тестовый датафрейм с транзакциями."""
    return pd.DataFrame({
        "Дата операции": pd.to_datetime([
            "2021-10-15",  # попадает в 3 месяца (88 дней до 31.12)
            "2021-11-15",  # попадает
            "2021-12-31",  # попадает
            "2021-05-01",  # НЕ попадает (старая)
            "2021-11-20",  # попадает, но другая категория
        ]),
        "Сумма операции": [-100.0, -200.0, 500.0, -300.0, -50.0],
        "Категория": ["Супермаркеты", "Супермаркеты", "Супермаркеты", "Супермаркеты", "Кафе"]
    })


def test_spending_by_category_filters_by_category(sample_dataframe):
    """Тест: отчёт оставляет только выбранную категорию."""
    # Строка с Кафе уже есть в фикстуре, добавлять вручную не нужно
    result = spending_by_category(sample_dataframe, "Супермаркеты", "2021-12-31")

    assert isinstance(result, pd.DataFrame)
    assert all(result["Категория"] == "Супермаркеты")
    # Должно остаться 2 строки: -100.0 и -200.0 (500 — это доход)
    assert len(result) == 2

def test_spending_by_category_filters_by_date(sample_dataframe):
    """Тест: отчёт берет только последние 3 месяца от указанной даты."""
    result = spending_by_category(sample_dataframe, "Супермаркеты", "2021-12-31")

    # Майская транзакция (2021-05-01) должна отсечься
    dates = result["Дата операции"].dt.strftime("%Y-%m-%d").tolist()
    assert "2021-05-01" not in dates


