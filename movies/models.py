from django.db import models
from django.conf import settings
from simple_history.models import HistoricalRecords
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils.timezone import localdate

def validate_year(value):
    current_year = localdate().year

    if not 1888 <= value <= current_year:
        raise ValidationError(
            f"Год выпуска должен быть от 1888 до {current_year} включительно."
        )

class Genre(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Movie(models.Model):

    title = models.CharField(max_length=200)

    genres = models.ManyToManyField(
        Genre,
        related_name="movies",
        blank=True
    )

    year = models.PositiveSmallIntegerField(
        validators=[validate_year]
    )
    duration_min = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    is_series = models.BooleanField(default=False)
    archived = models.BooleanField(default=False)
    
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.title} ({self.year})"


class Review(models.Model):

    movie = models.ForeignKey(
        Movie,
        on_delete=models.PROTECT,
        related_name="reviews"
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    rating = models.PositiveSmallIntegerField()
    text = models.TextField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__range=(1, 10)),
                name="rating_1_to_10"
            )
        ]

    def __str__(self):
        return f"{self.owner} — {self.movie} ({self.rating}/10)"
