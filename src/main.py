from src.utils import load_transactions
from src.services import investment_bank


def main():
    print("--- Запуск анализа Инвесткопилки ---")

    # 1. Загружаем данные из Excel
    df = load_transactions()
    if df.empty:
        print("Ошибка: Данные не загружены. Проверьте файл data/operations.xlsx")
        return

    # 2. Превращаем DataFrame в список словарей, как требует ТЗ
    # (Функция investment_bank принимает List[Dict[str, Any]], а не таблицу pandas)
    transactions_list = df.to_dict(orient="records")

    # 3. Задаем месяц и лимит для проверки
    month_to_test = "2021-12"  # Декабрь 2021 года
    limit = 50  # Шаг округления

    try:
        # 4. Вызываем  функцию
        total_kopilka = investment_bank(month_to_test, transactions_list, limit)

        print(f"\nМесяц: {month_to_test}")
        print(f"Шаг округления: {limit} руб.")
        print(f"Сумма в Инвесткопилку: {total_kopilka} руб.")
    except ValueError as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()