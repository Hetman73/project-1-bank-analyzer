import pandas as pd
import requests
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()

logger = logging.getLogger(__name__)


def get_greeting(datetime_str: str) -> str:
    """Возвращает приветствие в зависимости от времени."""
    dt = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
    hour = dt.hour
    if 4 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 24:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_cards_data(df: pd.DataFrame) -> list:
    """Считает траты и кешбэк по каждой карте."""
    cards = []
    card_groups = df.groupby('Номер карты')['Сумма операции'].sum()

    for card_num, total_spent in card_groups.items():
        last_digits = str(card_num).replace('*', '')
        cashback = round((total_spent / 100) * 1, 2)

        cards.append({
            "last_digits": last_digits,
            "total_spent": round(total_spent, 2),
            "cashback": cashback
        })
    return cards


def get_top_transactions(df: pd.DataFrame, top_n: int = 5) -> list:
    """Возвращает топ-N крупнейших транзакций (только расходы)."""
    # Исключаем пополнения, чтобы в топ не попали зачисления на карту
    expenses_only = df[df['Категория'] != 'Пополнения']

    # Сортируем по сумме по убыванию и берем первые N
    top_df = expenses_only.nlargest(top_n, 'Сумма операции')

    transactions = []
    for _, row in top_df.iterrows():
        date_formatted = row['Дата операции'].strftime('%d.%m.%Y')
        transactions.append({
            "date": date_formatted,
            "amount": round(row['Сумма операции'], 2),
            "category": row['Категория'],
            "description": row['Описание']
        })
    return transactions

def get_currency_rates(currencies: list) -> list:
    """Получает курсы валют с сайта ЦБ РФ."""
    url = "https://www.cbr-xml-daily.ru/daily_json.js"
    rates = []
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        for currency in currencies:
            if currency in data.get("Valute", {}):
                valute_info = data["Valute"][currency]
                rate = valute_info["Value"] / valute_info["Nominal"]
                rates.append({
                    "currency": currency,
                    "rate": round(rate, 2)
                })
    except Exception as e:
        logger.error(f"Ошибка при получении курсов валют: {e}")

    return rates


def get_stock_prices(stocks: list) -> list:
    """Получает цены на акции через Finnhub."""
    api_key = os.getenv("FINNHUB_API_KEY")
    if not api_key:
        logger.error("API ключ Finnhub не найден! Проверьте файл .env")
        return []

    prices = []
    for symbol in stocks:
        url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={api_key}"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            current_price = data.get("c")
            if current_price is not None and current_price != 0:
                prices.append({
                    "stock": symbol,
                    "price": round(current_price, 2)
                })
            else:
                logger.warning(f"Не удалось получить цену для {symbol}")
        except Exception as e:
            logger.error(f"Ошибка при получении цены {symbol}: {e}")

    return prices


def main_page(datetime_str: str, df: pd.DataFrame, settings: dict) -> dict:
    """Главная функция, собирающая весь ответ для Главной страницы."""
    # 1. Приветствие
    greeting = get_greeting(datetime_str)

    # 2. Фильтрация данных по дате
    dt = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
    start_of_month = dt.replace(day=1, hour=0, minute=0, second=0)

    df_copy = df.copy()
    df_copy['Дата операции'] = pd.to_datetime(df_copy['Дата операции'], format='%d.%m.%Y %H:%M:%S', errors='coerce')

    filtered_df = df_copy[(df_copy['Дата операции'] >= start_of_month) & (df_copy['Дата операции'] <= dt)]
    expenses_df = filtered_df[filtered_df['Сумма операции'] > 0]

    # 3. Собираем данные по картам и транзакциям
    cards_data = get_cards_data(expenses_df)
    top_transactions = get_top_transactions(expenses_df)

    # 4. Получаем валюты и акции
    user_currencies = settings.get("user_currencies", ["USD", "EUR"])
    user_stocks = settings.get("user_stocks", ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"])

    currency_rates = get_currency_rates(user_currencies)
    stock_prices = get_stock_prices(user_stocks)

    return {
        "greeting": greeting,
        "cards": cards_data,
        "top_transactions": top_transactions,
        "currency_rates": currency_rates,
        "stock_prices": stock_prices
    }