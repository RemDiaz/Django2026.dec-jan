from django.contrib import admin
from .models import Genre, Movie, Review
from simple_history.admin import SimpleHistoryAdmin

@admin.register(Movie)
class MovieAdmin(SimpleHistoryAdmin):
    
    history_list_display = ["duration_min"]

admin.site.register([Genre, Review])
