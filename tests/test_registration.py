import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."


def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."


def test_add_existing_user(setup_database, connection):
    """Тест добавления существующего пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    test = add_user('testuser', 'testuser@example.com', 'password123')
    assert not test, "Пользователь должен быть отказан из за наличие того же логина."


def test_successful_user_auth(setup_database, connection):
    """Тест правильной аутентификаций существующего пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    test = authenticate_user('testuser', 'password123')
    assert test, "Аутентификация ДОЛЖНА быть пройдена."


def test_unreal_user_auth(setup_database, connection):
    """Тест аутентификаций несуществующего пользователя."""
    test = authenticate_user('fakedata', 'fakeuser')
    assert not test, "Аутентификация НЕ должна быть пройдена по причине несуществующего пользователя."


def test_incorrect_password_auth(setup_database, connection):
    """Тест неправильного пароля."""
    add_user('testuser', 'testuser@example.com', 'password123')
    test = authenticate_user('testuser', 'fakepassword')
    assert not test, "Аутентификация НЕ должна быть пройдена по причине неправильного пароля."


def test_display_users(setup_database, connection, capsys):
    """Тест неправильного пароля."""
    add_user('testuser', 'testuser@example.com', 'password123')
    display_users()
    test = capsys.readouterr().out
    assert "testuser" in test, "Имя не было найдено."
    assert "testuser@example.com" in test, "Почта пользователя не была найдена."
# Возможные варианты тестов:
"""
Тест добавления пользователя с существующим логином.
Тест успешной аутентификации пользователя.
Тест аутентификации несуществующего пользователя.
Тест аутентификации пользователя с неправильным паролем.
Тест отображения списка пользователей.
"""