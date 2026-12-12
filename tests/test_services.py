import pytest
from src.services import investment_bank

# Создаем тестовые данные (список словарей, как требует ТЗ)
@pytest.fixture
def sample_transactions():
    return [
        # Покупка в декабре 2021 на 1712 руб (должна округлиться до 1750, в копилку 38)
        {"Дата операции": "15.12.2021 10:00:00", "Сумма операции": 1712.0, "Статус": "OK"},
        # Покупка в декабре 2021 на 100 руб (уже кратна 50, в копилку 0)
        {"Дата операции": "20.12.2021 12:00:00", "Сумма операции": 100.0, "Статус": "OK"},
        # Покупка в ноябре 2021 (не должна попасть в декабрьский отчет)
        {"Дата операции": "10.11.2021 15:00:00", "Сумма операции": 150.0, "Статус": "OK"},
        # Неуспешная операция (Статус FAILED, не должна считаться)
        {"Дата операции": "22.12.2021 18:00:00", "Сумма операции": 500.0, "Статус": "FAILED"},
    ]

def test_investment_bank_correct_month(sample_transactions):
    # Считаем за декабрь 2021 с шагом 50
    result = investment_bank("2021-12", sample_transactions, 50)
    # Должно быть: 38 (от 1712) + 0 (от 100) = 38.0
    assert result == 38.0

def test_investment_bank_no_data_for_month(sample_transactions):
    # Считаем за январь 2022 (там нет транзакций)
    result = investment_bank("2022-01", sample_transactions, 50)
    assert result == 0.0

def test_investment_bank_invalid_limit(sample_transactions):
    # Проверяем, что при неверном шаге (например, 30) выбрасывается ошибка
    with pytest.raises(ValueError, match="Предел округления должен быть 10, 50 или 100."):
        investment_bank("2021-12", sample_transactions, 30)