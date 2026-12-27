"""Проверки API отзывов."""

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Review


class ReviewAPITests(APITestCase):
    """Проверяет создание отзывов и доступ к ним."""
    fixtures = ["catalog"]

    def setUp(self):
        user_model = get_user_model()

        self.user_anna = user_model.objects.create_user(
            username="UserAnna"
        )
        self.user_alex = user_model.objects.create_user(
            username="UserAlex"
        )

        self.url = "/api/reviews/"

    def post_review(self, rating):
        """Отправляет отзыв с указанной оценкой."""

        data = {
            "movie": 7,
            "rating": rating,
            "text": "Точный финал"
        }

        return self.client.post(self.url, data, format="json")

    def check_rejected_rating(self, rating):
        """Проверяет отказ без изменения сохранённых отзывов."""

        before = list(Review.objects.values())

        response = self.post_review(rating)

        self.assertEqual(response.status_code, 400)
        self.assertIn("rating", response.data)
        self.assertTrue(response.data["rating"])
        self.assertEqual(list(Review.objects.values()), before)

    def test_create_review(self):
        """Проверяет сохранение отзыва с оценкой 10 и отказ при 11."""

        self.client.force_login(self.user_anna)

        response = self.post_review(10)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Review.objects.count(), 1)

        review = Review.objects.get()

        self.assertEqual(review.pk, response.data["id"])
        self.assertEqual(review.owner, self.user_anna)
        self.assertEqual(review.movie_id, 7)
        self.assertEqual(review.rating, 10)
        self.assertEqual(review.text, "Точный финал")

        self.check_rejected_rating(11)

    def test_invalid_rating(self):
        """Проверяет оценку 1 и отказ при нуле или дробном значении."""

        self.client.force_login(self.user_anna)

        response = self.post_review(1)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Review.objects.get().rating, 1)

        self.check_rejected_rating(0)
        self.check_rejected_rating(7.5)

    def test_guest_cannot_create_review(self):
        """Проверяет запрет на создание отзыва гостем."""

        response = self.post_review(10)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

    def test_only_own_reviews(self):
        """Проверяет, что пользователь видит только свои отзывы."""

        own = Review.objects.create(
            owner=self.user_anna,
            movie_id=7,
            rating=10,
            text="Точный финал"
        )

        other = Review.objects.create(
            owner=self.user_alex,
            movie_id=8,
            rating=8,
            text="Жду продолжения"
        )

        self.client.force_login(self.user_anna)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            [item["id"] for item in response.data],
            [own.pk]
        )

        self.assertCountEqual(
            Review.objects.all(),
            [own, other]
        )
