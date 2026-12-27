from rest_framework import mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated, DjangoModelPermissions
from django_filters.rest_framework import DjangoFilterBackend
from .filters import MovieFilter
from rest_framework.filters import SearchFilter
from django.utils.timezone import localdate
from rest_framework.decorators import action

from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer


class MoviePagination(PageNumberPagination):

    page_size = 10


class MovieViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):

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

        return movies

    @action(detail=False, methods=["get"])
    def recent(self, request):
        return self.list(request)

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