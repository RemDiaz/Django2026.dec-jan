"""Сериализация данных каталога и отзывов."""

from rest_framework import serializers
from .models import Genre, Movie, Review


class GenreSerializer(serializers.ModelSerializer):
    """Возвращает идентификатор и название жанра."""

    class Meta:
        model = Genre
        fields = ("id", "name")


class MovieSerializer(serializers.ModelSerializer):
    """Представляет запись каталога вместе с жанрами."""

    genres = GenreSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = (
            "id",
            "title",
            "genres",
            "year",
            "duration_min",
            "is_series",
            "archived"
        )

class ReviewSerializer(serializers.ModelSerializer):
    """Проверяет оценку и защищает поле автора от изменения."""

    rating = serializers.IntegerField(min_value=1, max_value=10, error_messages = {
        "min_value": "Минимальная оценка — {min_value}.",
        "max_value": "Максимальная оценка — {max_value}.",
        "invalid": "Введите целое число от 1 до 10.",
    })

    class Meta:
        model = Review
        fields = ("id", "movie", "owner", "rating", "text")
        read_only_fields = ("owner",)

class MovieReviewSerializer(ReviewSerializer):
    """Использует фильм из адреса запроса при создании отзыва."""

    movie = serializers.PrimaryKeyRelatedField(read_only=True)
