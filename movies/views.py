from rest_framework import mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .filters import MovieFilter
from rest_framework.filters import SearchFilter

from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer


class MoviePagination(PageNumberPagination):

    page_size = 10


class MovieViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = Movie.objects.prefetch_related("genres").order_by("title", "id")
    serializer_class = MovieSerializer
    permission_classes = [AllowAny]
    pagination_class = MoviePagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = MovieFilter
    search_fields = ["title"]

class ReviewViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet
):

    serializer_class = ReviewSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Review.objects.filter(
            owner=self.request.user
        ).order_by("id")

    def perform_create(self, serializer):

        serializer.save(owner=self.request.user)