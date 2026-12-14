import pandas as pd
import requests
import os
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
load_dotenv()
logger = logging.getLogger(__name__)

# ==========================================
# БЛОК 1. ОБЩИЕ ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (API и фильтры)
# ==========================================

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


def filter_by_period(df: pd.DataFrame, end_date: datetime, period: str) -> pd.DataFrame:
    """Фильтрует DataFrame по заданному периоду (W, M, Y, ALL)."""
    df_copy = df.copy()
    if not pd.api.types.is_datetime64_any_dtype(df_copy['Дата операции']):
        df_copy['Дата операции'] = pd.to_datetime(df_copy['Дата операции'], format='%d.%m.%Y %H:%M:%S', errors='coerce')

    if period == 'W':
        start_date = end_date - timedelta(days=7)
    elif period == 'Y':
        start_date = end_date.replace(month=1, day=1, hour=0, minute=0, second=0)
    elif period == 'ALL':
        start_date = datetime(1900, 1, 1)
    else: # 'M' по умолчанию
        start_date = end_date.replace(day=1, hour=0, minute=0, second=0)

    return df_copy[(df_copy['Дата операции'] >= start_date) & (df_copy['Дата операции'] <= end_date)]


# ==========================================
# БЛОК 2. СТРАНИЦА "ГЛАВНАЯ" (main_page)
# ==========================================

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


# ==========================================
# БЛОК 3. СТРАНИЦА "СОБЫТИЯ" (events_page)
# ==========================================

def get_expenses_data(df: pd.DataFrame) -> dict:
    """
    Формирует данные по расходам для страницы «События».
    Разделяет на «Основные» (топ-7 + Остальное) и «Переводы и наличные».
    """
    # Берем только траты (сумма > 0) и исключаем пополнения
    expenses_df = df[(df['Сумма операции'] > 0) & (df['Категория'] != 'Пополнения')].copy()

    # Общая сумма расходов
    total_expenses = round(expenses_df['Сумма операции'].sum())

    # 1. Раздел «Переводы и наличные»
    transfers_cash_df = expenses_df[expenses_df['Категория'].isin(['Наличные', 'Переводы'])]
    transfers_cash = []
    if not transfers_cash_df.empty:
        grouped_tc = transfers_cash_df.groupby('Категория')['Сумма операции'].sum().round().astype(int)
        for cat, amount in grouped_tc.items():
            transfers_cash.append({"category": cat, "amount": int(amount)})

    # 2. Раздел «Основные» (все остальные категории)
    main_df = expenses_df[~expenses_df['Категория'].isin(['Наличные', 'Переводы'])].copy()
    main_categories = []

    if not main_df.empty:
        # Группируем по категориям и сортируем по убыванию
        grouped_main = main_df.groupby('Категория')['Сумма операции'].sum().sort_values(ascending=False).round().astype(
            int)

        # Берем топ-7 категорий
        top_7 = grouped_main.head(7)
        for cat, amount in top_7.items():
            main_categories.append({"category": cat, "amount": int(amount)})

        # Если есть еще категории, суммируем их в «Остальное»
        if len(grouped_main) > 7:
            other_amount = int(grouped_main.iloc[7:].sum())
            main_categories.append({"category": "Остальное", "amount": other_amount})

    return {
        "total_amount": int(total_expenses),
        "main": main_categories,
        "transfers_and_cash": transfers_cash
    }


def get_income_data(df: pd.DataFrame) -> dict:
    """
    Формирует данные по поступлениям для страницы «События».
    """
    # В нашем файле пополнения имеют категорию "Пополнения"
    income_df = df[df['Категория'] == 'Пополнения'].copy()

    total_income = round(income_df['Сумма операции'].sum())
    main_income = []

    if not income_df.empty:
        grouped_income = income_df.groupby('Категория')['Сумма операции'].sum().sort_values(
            ascending=False).round().astype(int)
        for cat, amount in grouped_income.items():
            main_income.append({"category": cat, "amount": int(amount)})

    return {
        "total_amount": int(total_income),
        "main": main_income
    }


def events_page(datetime_str: str, df: pd.DataFrame, settings: dict, period: str = "M") -> dict:
    """
    Главная функция для Страницы «События».
    """
    dt = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")

    # 1. Фильтруем данные по периоду
    filtered_df = filter_by_period(df, dt, period)

    # 2. Считаем расходы и доходы
    expenses_data = get_expenses_data(filtered_df)
    income_data = get_income_data(filtered_df)

    # 3. Получаем валюты и акции (используем функции, написанные ранее)
    user_currencies = settings.get("user_currencies", ["USD", "EUR"])
    user_stocks = settings.get("user_stocks", ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"])
    currency_rates = get_currency_rates(user_currencies)
    stock_prices = get_stock_prices(user_stocks)

    return {
        "expenses": expenses_data,
        "income": income_data,
        "currency_rates": currency_rates,
        "stock_prices": stock_prices
    }




































































































