import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection


def test_django_settings_loaded():
    assert settings.configured
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_postgresql_database_backend():
    assert connection.vendor == "postgresql"


def test_custom_user_model():
    User = get_user_model()

    assert User.__name__ == "User"
    assert User._meta.app_label == "accounts"


@pytest.mark.django_db
def test_database_connection():
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        result = cursor.fetchone()

    assert result[0] == 1


def test_all_ten_user_roles_exist():
    User = get_user_model()

    assert len(User.Role.choices) == 10




# QA watcher automatic detection test
