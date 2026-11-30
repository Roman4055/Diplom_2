import random
import string

import allure


@allure.step('Сгенерировать уникальные данные пользователя')
def generate_user_data():
    """Возвращает уникальные данные для регистрации тестового пользователя."""
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return {
        'email': f'test_{suffix}@yandex.ru',
        'password': 'P@ssw0rd123',
        'name': f'Test User {suffix}',
    }
