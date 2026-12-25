from django.db import models
from django.conf import settings
from simple_history.models import HistoricalRecords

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

    year = models.PositiveSmallIntegerField()
    duration_min = models.PositiveIntegerField()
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
