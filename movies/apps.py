"""Регистрация приложения movies в Django."""

from django.apps import AppConfig

class MoviesConfig(AppConfig):
    """Задаёт имя приложения и тип первичного ключа."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'movies'
