import json
import pandas as pd
import pytest
from src.utils import load_transactions, load_user_settings


def test_load_transactions_success(tmp_path):
    """Тест: успешная загрузка транзакций из Excel."""
    # Создаем временный файл Excel с тестовыми данными
    test_file = tmp_path / "test_operations.xlsx"
    df_mock = pd.DataFrame({
        "Дата операции": ["2021-12-01", "2021-12-02"],
        "Сумма операции": [-100, -200],
        "Категория": ["Супермаркеты", "Кафе"]
    })
    df_mock.to_excel(test_file, index=False)

    # Загружаем через нашу функцию
    result = load_transactions(file_path=str(test_file))

    # Проверяем, что данные загрузились корректно
    assert not result.empty
    assert len(result) == 2
    assert "Категория" in result.columns
    assert result.iloc[0]["Категория"] == "Супермаркеты"


def test_load_transactions_file_not_found():
    """Тест: если файл не найден, возвращается пустой DataFrame."""
    result = load_transactions(file_path="non_existent_file.xlsx")

    assert isinstance(result, pd.DataFrame)
    assert result.empty


def test_load_user_settings_success(tmp_path):
    """Тест: успешная загрузка настроек из JSON."""
    # Создаем временный JSON-файл
    test_file = tmp_path / "test_settings.json"
    settings_mock = {"rounding_step": 100, "currency": "RUB"}

    with open(test_file, "w", encoding="utf-8") as f:
        json.dump(settings_mock, f)

    # Загружаем через нашу функцию
    result = load_user_settings(file_path=str(test_file))

    # Проверяем
    assert isinstance(result, dict)
    assert result["rounding_step"] == 100
    assert result["currency"] == "RUB"


