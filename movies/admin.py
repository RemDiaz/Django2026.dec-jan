"""Администрирование каталога и экспорт в Excel."""

from django.contrib import admin
from import_export import resources
from import_export.admin import ExportMixin
from import_export.fields import Field
from import_export.formats.base_formats import XLSX
from import_export.widgets import IntegerWidget
from simple_history.admin import SimpleHistoryAdmin
from .models import Genre, Movie, Review


class MovieResource(resources.ModelResource):
    """Определяет столбцы выгрузки каталога."""

    id = Field(attribute="id", column_name="ID записи", widget=IntegerWidget())
    title = Field(attribute="title", column_name="Название")
    genres = Field(column_name="Жанры")
    year = Field(attribute="year", column_name="Год выпуска", widget=IntegerWidget())
    is_series = Field(column_name="Тип записи")
    duration_min = Field(
        attribute="duration_min", column_name="Длительность, мин", widget=IntegerWidget()
    )

    class Meta: # pylint: disable=too-few-public-methods
        """Задаёт модель и поля для экспорта."""

        model = Movie
        fields = ("id", "title", "genres", "year", "is_series", "duration_min")

    def dehydrate_genres(self, movie):
        """Объединяет названия жанров в алфавитном порядке."""
        return ", ".join(sorted(genre.name for genre in movie.genres.all()))

    def dehydrate_is_series(self, movie):
        """Возвращает тип записи словами."""
        return "Сериал" if movie.is_series else "Фильм"


@admin.register(Movie)
class MovieAdmin(ExportMixin, SimpleHistoryAdmin):
    """Настраивает список, форму и экспорт фильмов и сериалов."""

    list_display = (
        "title",
        "year",
        "duration",
        "is_series",
        "archived"
    )

    search_fields = ("title",)

    list_filter = (
        "archived",
        "is_series",
        "genres",
        "year"
    )

    fieldsets = (
        ("Основные сведения", {
            "fields": ("title", "year", "genres")
        }),
        ("Формат и длительность", {
            "fields": ("is_series", "duration_min")
        }),
        ("Статус записи", {
            "fields": ("archived",)
        }),
    )

    filter_horizontal = ("genres",)
    history_list_display = ["duration_min"]
    resource_classes = [MovieResource]
    export_formats = [XLSX]
    skip_export_form = True

    @admin.display(description="Длительность", ordering="duration_min")
    def duration(self, movie):
        """Показывает длительность в часах и минутах."""
        hours, minutes = divmod(movie.duration_min, 60)

        if hours:
            return f"{hours} ч {minutes:02d} мин"

        return f"{minutes} мин"

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.prefetch_related("genres").order_by("id")

admin.site.register([Genre, Review])
