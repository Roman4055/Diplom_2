import pytest
import allure

from helpers import generate_user_data
from tokens import Tokens


class TestUserAuth:

    @allure.title('Регистрация уникального пользователя')
    def test_create_unique_user(self, user_methods):
        data = generate_user_data()

        with allure.step('Зарегистрировать пользователя с уникальным email'):
            resp = user_methods.create_user(data['email'], data['password'], data['name'])

        with allure.step('Проверить ответ: 200, success, данные пользователя'):
            assert resp.status_code == 200
            body = resp.json()
            assert body['success'] is True
            assert body['user']['email'] == data['email']
            assert body['user']['name'] == data['name']

        with allure.step('Удалить тестового пользователя'):
            try:
                login = user_methods.login_user(data['email'], data['password'])
                if login.status_code == 200:
                    tokens = Tokens.from_response(login.json())
                    user_methods.delete_user(tokens.access_token)
            except Exception as e:
                print(f'Не удалось удалить пользователя после теста: {e}')

    @allure.title('Регистрация существующего пользователя (ошибка 403)')
    def test_create_existing_user(self, registered_user, user_methods):
        with allure.step('Повторно зарегистрировать того же пользователя'):
            resp = user_methods.create_user(
                registered_user['email'],
                registered_user['password'],
                registered_user['name']
            )

        with allure.step('Проверить ответ: 403, «User already exists»'):
            assert resp.status_code == 403
            data = resp.json()
            assert data['success'] is False
            assert 'User already exists' in data['message']

    @allure.title('Регистрация без одного из обязательных полей (ошибка 403)')
    @pytest.mark.parametrize('missing_field', ['email', 'password', 'name'])
    def test_create_missing_fields(self, user_methods, missing_field):
        data = {'email': 'test@yandex.ru', 'password': '123', 'name': 'User'}
        del data[missing_field]

        with allure.step(f'Отправить запрос без поля {missing_field}'):
            resp = user_methods.create_user(
                data.get('email'), data.get('password'), data.get('name')
            )

        with allure.step('Проверить ответ: 403, «required fields»'):
            assert resp.status_code == 403
            body = resp.json()
            assert body['success'] is False
            assert 'required fields' in body['message']

    @allure.title('Успешный логин существующего пользователя')
    def test_login_success(self, registered_user, user_methods):
        with allure.step('Авторизоваться под созданным пользователем'):
            resp = user_methods.login_user(
                registered_user['email'],
                registered_user['password']
            )

        with allure.step('Проверить ответ: 200, accessToken и refreshToken'):
            assert resp.status_code == 200
            data = resp.json()
            assert data['success'] is True
            assert 'accessToken' in data
            assert 'refreshToken' in data

    @allure.title('Логин с неверными данными (ошибка 401)')
    @pytest.mark.parametrize('wrong_email, wrong_pass', [
        ('wrong@email.com', '123'),
        ('test@yandex.ru', 'wrong_password'),
    ])
    def test_login_invalid_credentials(self, user_methods, wrong_email, wrong_pass):
        with allure.step(f'Авторизоваться с неверными данными: {wrong_email}'):
            resp = user_methods.login_user(wrong_email, wrong_pass)

        with allure.step('Проверить ответ: 401, «incorrect»'):
            assert resp.status_code == 401
            data = resp.json()
            assert data['success'] is False
            assert 'incorrect' in data['message']
