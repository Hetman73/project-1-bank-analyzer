import sys
import json
import os
from src.utils import load_transactions, load_user_settings
from src.services import investment_bank, get_cashback_categories, simple_search, search_phone_numbers, search_transfers_to_individuals
from src.views import main_page, events_page
from src.reports import spending_by_category

def run_kopilka():
    """Запуск анализа Инвесткопилки."""
    print("--- Запуск анализа Инвесткопилки ---")
    df = load_transactions()
    if df.empty:
        return

    transactions_list = df.to_dict(orient="records")
    month_to_test = "2021-12"
    limit = 50

    try:
        total_kopilka = investment_bank(month_to_test, transactions_list, limit)
        print(f"\nМесяц: {month_to_test}")
        print(f"Шаг округления: {limit} руб.")
        print(f"Сумма в Инвесткопилку: {total_kopilka} руб.")
    except ValueError as e:
        print(f"Ошибка: {e}")



def run_cashback():
    """Запуск теста Выгодных категорий кешбэка."""
    print("--- Тест Выгодных категорий кешбэка ---")
    df = load_transactions()
    if df.empty:
        return

    # Тестируем за декабрь 2021
    result = get_cashback_categories(df, year=2021, month=12)

    # Красиво выводим результат
    print(json.dumps(result, ensure_ascii=False, indent=2))


def run_search():
    """Запуск теста Простого поиска."""
    print("--- Тест Простого поиска ---")
    df = load_transactions()
    if df.empty:
        return

    # Ищем, например, "Лента" (или "супермаркеты")
    search_query = "Лента"
    result = simple_search(df, search_query)

    print(json.dumps(result, ensure_ascii=False, indent=2))


def run_phone_search():
    print("--- Тест Поиска по телефонам ---")
    df = load_transactions()
    if df.empty:
        return

    result = search_phone_numbers(df)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def run_transfers_search():
    print("--- Тест Поиска переводов физлицам ---")
    df = load_transactions()
    if df.empty:
        return

    result = search_transfers_to_individuals(df)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def run_main_page():
    """Запуск теста Главной страницы."""
    print("--- Тест Главной страницы ---")
    df = load_transactions()
    settings = load_user_settings()
    test_date = "2021-12-31 16:44:00"

    result = main_page(test_date, df, settings)

    # 1. Выводим в консоль (для быстрой проверки)
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # 2. Сохраняем в файл
    # Убедимся, что папка data существует
    os.makedirs("data", exist_ok=True)

    file_path = "data/main_page_response.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n[INFO] JSON-ответ успешно сохранен в файл: {file_path}")


def run_events_page():
    print("--- Тест Страницы События ---")
    df = load_transactions()
    settings = load_user_settings()
    test_date = "2021-12-31 16:44:00"

    # Запускаем за месяц ('M')
    result = events_page(test_date, df, settings, period="M")

    # Сохраняем в файл
    os.makedirs("data", exist_ok=True)
    with open("data/events_page_response.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("[INFO] JSON сохранен в data/events_page_response.json")


def run_report_cat():
    """Запуск отчёта «Траты по категории»."""
    print("--- Отчёт: Траты по категории ---")
    df = load_transactions()
    if df.empty:
        return

    category = sys.argv[2] if len(sys.argv) > 2 else "Супермаркеты"
    date = None
    if "--date" in sys.argv:
        date = sys.argv[sys.argv.index("--date") + 1]

    result = spending_by_category(df, category, date)
    print(f"[INFO] Категория: {category}")
    print(f"[INFO] Строк в отчёте: {len(result)}")
    print("[INFO] Отчёт сохранён в data/reports/")


def main():
    """Главная функция, которая решает, что запускать (функция диспетчер или маршрутизатор)."""
    if len(sys.argv) > 1: # проверяем есть ли что то в командной строке после "python -m src.main"
        command = sys.argv[1] # сохраняем в переменную что напечатали и сравниваем
        if command == "kopilka":
            run_kopilka()
        elif command == "cashback":
            run_cashback()
        elif command == "search":
            run_search()
        elif command == "phones":
            run_phone_search()
        elif command == "transfers":
            run_transfers_search()
        elif command == "main_page":
            run_main_page()
        elif command == "events":
            run_events_page()
        elif command == "report_cat":
            run_report_cat()
        else:
            print("Неизвестная команда. Доступные: kopilka, cashback, search, "
                  "phones, transfers, events, main_page, report_cat")
    else:
        print("Аргумент не передан. Запускаю обе проверки по очереди...\n")
        run_kopilka()
        print("\n" + "="*40 + "\n")
        run_main_page()

if __name__ == "__main__":
    main()