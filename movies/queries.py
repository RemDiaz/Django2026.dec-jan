"""Тематические подборки фильмов и сериалов."""

from django.db.models import Q
from django.utils.timezone import localdate

from .models import Movie


def long_movies_or_new_series():
    """Выбирает вне архива фильмы от 90 минут или сериалы после 2020 года."""

    long_movies = Q(is_series=False) & Q(duration_min__gte=90)
    new_series = Q(is_series=True) & Q(year__gt=2020)

    return Movie.objects.filter(
        (long_movies | new_series) & ~Q(archived=True)
    )


def series_or_premieres(start_year, end_year):
    """Выбирает в заданном периоде сериалы или премьеры текущего года от 45 минут."""

    return Movie.objects.filter(
        (Q(is_series=True) | Q(year=localdate().year))
        & Q(year__range=(start_year, end_year))
        & ~Q(duration_min__lt=45)
    )
