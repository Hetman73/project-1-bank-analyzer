from src.utils import load_transactions, load_user_settings
from src.services import calculate_total_kopilka


def main():
    print("--- Запуск анализа Инвесткопилки ---")

    # 1. Загружаем данные из Excel
    df = load_transactions()
    if df.empty:
        print("Ошибка: Данные не загружены. Проверьте файл data/operations.xlsx")
        return

    # 2. Загружаем настройки пользователя (шаг округления)
    settings = load_user_settings()
    # Если в JSON нет ключа, используем 50 по умолчанию
    step = settings.get("rounding_step", 50)
    print(f"Выбранный шаг округления: {step} руб.")

    # 3. Считаем общую сумму для копилки
    total_kopilka = calculate_total_kopilka(df, step)
    print(f"Общая сумма, которая уйдет в Инвесткопилку: {total_kopilka} руб.")


if __name__ == "__main__":
    main()