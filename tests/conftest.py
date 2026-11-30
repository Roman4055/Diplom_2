import pytest
import allure

from helpers import generate_user_data
from methods.user_methods import UserMethods
from methods.order_methods import OrderMethods
from tokens import Tokens


@pytest.fixture
def user_methods():
    return UserMethods()


@pytest.fixture
def order_methods():
    return OrderMethods()


@pytest.fixture
def registered_user(user_methods):
    """
    Создает пользователя, логинится и возвращает объект с токенами.
    Гарантированно удаляет пользователя после теста (даже если тест упал).

    Ассертов здесь нет: если подготовка не удалась, фикстура бросает
    исключение с понятным сообщением — ошибка будет привязана к фикстуре,
    а не выглядеть как фейл теста.
    """
    data = generate_user_data()

    with allure.step('Зарегистрировать тестового пользователя'):
        resp_reg = user_methods.create_user(data['email'], data['password'], data['name'])
        if resp_reg.status_code != 200:
            raise RuntimeError(
                f'Не удалось зарегистрировать пользователя: '
                f'{resp_reg.status_code} {resp_reg.text}'
            )

    with allure.step('Авторизоваться и получить токены'):
        resp_login = user_methods.login_user(data['email'], data['password'])
        if resp_login.status_code != 200:
            raise RuntimeError(
                f'Не удалось авторизоваться после регистрации: '
                f'{resp_login.status_code} {resp_login.text}'
            )

    tokens = Tokens.from_response(resp_login.json())

    user_obj = {
        'email': data['email'],
        'password': data['password'],
        'name': data['name'],
        'tokens': tokens,
        'refresh_token': tokens.refresh_token,
    }

    yield user_obj

    with allure.step('Удалить тестового пользователя'):
        try:
            user_methods.delete_user(user_obj['tokens'].access_token)
        except Exception as e:
            print(f'Не удалось удалить пользователя после теста: {e}')


@pytest.fixture
def valid_ingredient_ids(order_methods):
    """Возвращает ID первых трёх ингредиентов из ручки /api/ingredients."""
    with allure.step('Получить список ингредиентов'):
        resp = order_methods.get_ingredients()
        if resp.status_code != 200:
            raise RuntimeError(
                f'Не удалось получить ингредиенты: {resp.status_code} {resp.text}'
            )

    data = resp.json()
    return [item['_id'] for item in data['data'][:3]]
