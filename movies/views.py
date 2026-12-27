"""API каталога и личных отзывов."""

from django.utils.timezone import localdate
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, viewsets, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated, DjangoModelPermissions
from rest_framework.response import Response

from .filters import MovieFilter
from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer, MovieReviewSerializer


class MoviePagination(PageNumberPagination):
    """Выводит по десять записей на странице."""

    page_size = 10


class MovieViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    """Обрабатывает запросы к каталогу фильмов и сериалов."""

    queryset = Movie.objects.prefetch_related("genres").order_by("title", "id")
    serializer_class = MovieSerializer
    permission_classes = [AllowAny]
    pagination_class = MoviePagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = MovieFilter
    search_fields = ["title"]

    def get_permissions(self):
        if self.action == "create":
            return [DjangoModelPermissions()]

        return super().get_permissions()

    def get_queryset(self):
        movies = super().get_queryset()

        if self.action == "recent":
            return movies.filter(
                year=localdate().year,
                is_series=False
            )
        if self.action == "list":
            year = self.kwargs.get("year")

            if year is not None:
                movies = movies.filter(year=year)

            title = self.request.query_params.get("title", "").strip()

            if title:
                movies = movies.filter(title=title)

        return movies

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Возвращает фильмы текущего года."""

        return self.list(request)

    @action(
        detail=True,
        methods=["post"],
        url_path="create-reviews",
        serializer_class=MovieReviewSerializer,
        authentication_classes=[SessionAuthentication],
        permission_classes=[IsAuthenticated],
    )
    def create_reviews(self, request, **_kwargs):
        """Сохраняет отзыв пользователя о фильме из адреса запроса."""

        movie = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(movie=movie, owner=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

class ReviewViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet
):
    """Позволяет просматривать, создавать и удалять свои отзывы."""

    serializer_class = ReviewSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Review.objects.filter(
            owner=self.request.user
        ).order_by("id")

    def perform_create(self, serializer):

        serializer.save(owner=self.request.user)
