"""Фильтры каталога фильмов и сериалов."""

from django_filters import rest_framework as filters

from .models import Movie


class MovieFilter(filters.FilterSet):
    """Отбирает записи по жанру, году, длительности, типу и статусу."""

    genre = filters.NumberFilter(field_name="genres__id")
    min_duration = filters.NumberFilter(field_name="duration_min", lookup_expr="gte")

    class Meta:
        model = Movie
        fields = ["genre", "year", "min_duration", "is_series", "archived"]
