import pytest
import allure


class TestCreateOrder:

    @allure.title('Создание заказа с авторизацией и ингредиентами')
    def test_create_order_authorized(self, registered_user, order_methods, valid_ingredient_ids):
        with allure.step('Создать заказ с авторизацией и валидными ингредиентами'):
            resp = order_methods.create_order(
                valid_ingredient_ids, tokens=registered_user['tokens']
            )

        with allure.step('Проверить ответ: 200, success, номер заказа'):
            assert resp.status_code == 200
            data = resp.json()
            assert data['success'] is True
            assert 'order' in data
            assert 'number' in data['order']

    @allure.title('Создание заказа без авторизации (заказ проходит, но анонимный)')
    def test_create_order_unauthorized(self, order_methods, valid_ingredient_ids):
        with allure.step('Создать заказ без заголовка Authorization'):
            resp = order_methods.create_order(valid_ingredient_ids, tokens=None)

        with allure.step('Проверить ответ: 200, success, номер заказа'):
            # Фактическое поведение API: заказы без токена разрешены (редирект
            # на /login происходит только в интерфейсе, а не в API)
            assert resp.status_code == 200
            data = resp.json()
            assert data['success'] is True
            assert 'number' in data['order']

    @allure.title('Создание заказа без ингредиентов (ошибка 400)')
    def test_create_order_empty_ingredients(self, registered_user, order_methods):
        with allure.step('Отправить заказ с пустым списком ингредиентов'):
            resp = order_methods.create_order([], tokens=registered_user['tokens'])

        with allure.step('Проверить ответ: 400, success=False'):
            assert resp.status_code == 400
            data = resp.json()
            assert data['success'] is False

    @allure.title('Создание заказа с неверным хешем ингредиента')
    @pytest.mark.xfail(
        reason='Баг: сервер отвечает 500 Internal Server Error на невалидный хеш '
               'ингредиента вместо обработки ошибки. По документации ожидается 400. '
               'Фиксируется как известный дефект стенда.'
    )
    def test_create_order_invalid_hash(self, registered_user, order_methods):
        with allure.step('Отправить заказ с несуществующим хешем ингредиента'):
            resp = order_methods.create_order(
                ['invalid_hash_123'], tokens=registered_user['tokens']
            )

        with allure.step('Проверить ответ: 400 Bad Request по документации'):
            assert resp.status_code == 400
