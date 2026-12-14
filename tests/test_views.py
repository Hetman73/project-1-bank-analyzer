import pytest
from datetime import datetime
import pandas as pd
from unittest.mock import patch
from src.views import main_page, events_page, filter_by_period, get_greeting


# Создаем тестовый DataFrame (маленькую копию вашего Excel)
@pytest.fixture
def sample_df():
    data = {
        'Дата операции': pd.to_datetime([
            '2021-12-01 10:00:00',
            '2021-12-15 12:00:00',
            '2021-11-20 15:00:00',  # Ноябрь (не должен попасть в декабрьский отчет)
            '2021-12-31 23:59:59'
        ]),
        'Сумма операции': [1000.0, 2000.0, 3000.0, 500.0],
        'Категория': ['Супермаркеты', 'Переводы', 'Супермаркеты', 'Наличные'],
        'Номер карты': ['*1234', '*1234', '*1234', '*5678'],
        'Описание': ['Покупка', 'Перевод', 'Покупка', 'Снятие'],
        'Статус': ['OK', 'OK', 'OK', 'OK']
    }
    return pd.DataFrame(data)


# --- ТЕСТЫ ДЛЯ СТРАНИЦЫ "ГЛАВНАЯ" ---

def test_get_greeting():
    assert get_greeting("2021-12-31 08:00:00") == "Доброе утро"
    assert get_greeting("2021-12-31 14:00:00") == "Добрый день"
    assert get_greeting("2021-12-31 20:00:00") == "Добрый вечер"
    assert get_greeting("2021-12-31 02:00:00") == "Доброй ночи"


@patch('src.views.get_currency_rates')
@patch('src.views.get_stock_prices')
def test_main_page_structure(mock_stocks, mock_currencies, sample_df):
    # Мокаем API, чтобы тест не ходил в интернет
    mock_currencies.return_value = [{"currency": "USD", "rate": 80.0}]
    mock_stocks.return_value = [{"stock": "AAPL", "price": 150.0}]

    result = main_page("2021-12-31 23:59:59", sample_df, {})

    assert "greeting" in result
    assert "cards" in result
    assert "top_transactions" in result
    assert "currency_rates" in result
    assert "stock_prices" in result


# --- ТЕСТЫ ДЛЯ ФИЛЬТРАЦИИ И СТРАНИЦЫ "СОБЫТИЯ" ---

def test_filter_by_period_month(sample_df):
    end_date = datetime(2021, 12, 31, 23, 59, 59)
    result = filter_by_period(sample_df, end_date, 'M')
    # Должно остаться только 3 декабрьские транзакции
    assert len(result) == 3


@patch('src.views.get_currency_rates')
@patch('src.views.get_stock_prices')
def test_events_page_structure(mock_stocks, mock_currencies, sample_df):
    mock_currencies.return_value = []
    mock_stocks.return_value = []

    result = events_page("2021-12-31 23:59:59", sample_df, {}, period="M")

    assert "expenses" in result
    assert "income" in result
    assert "currency_rates" in result
    assert "stock_prices" in result
    # Проверяем, что в расходах есть ключи из ТЗ
    assert "total_amount" in result["expenses"]
    assert "main" in result["expenses"]
    assert "transfers_and_cash" in result["expenses"]