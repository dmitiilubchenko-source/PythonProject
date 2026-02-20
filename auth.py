from werkzeug.security import generate_password_hash, check_password_hash
from db import create_user, get_user_by_name


def validate_credentials(user_name: str, password: str):
    if not user_name or not password:
        return "Заполни user_name и password"
    if len(user_name) < 3:
        return "user_name слишком короткий (минимум 3 символа)"
    if len(password) < 4:
        return "password слишком короткий (минимум 4 символа)"
    return None


def register_user(user_name: str, password: str):
    error = validate_credentials(user_name, password)
    if error:
        return False, error

    existing = get_user_by_name(user_name)
    if existing is not None:
        return False, "Такой user_name уже существует"

    password_hash = generate_password_hash(password)
    create_user(user_name, password_hash)
    return True, "OK"


def login_user(user_name: str, password: str):
    error = validate_credentials(user_name, password)
    if error:
        return False, error

    user = get_user_by_name(user_name)
    if user is None:
        return False, "Пользователь не найден"

    if not check_password_hash(user.password_hash, password):
        return False, "Неверный пароль"

    return True, "OK"
