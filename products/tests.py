from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, Product, Review


class CatalogTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.electronics = Category.objects.create(name="Электроника")
        cls.books = Category.objects.create(name="Книги")
        cls.headphones = Product.objects.create(
            name="Наушники", category=cls.electronics, price="1490.00"
        )
        cls.mouse = Product.objects.create(
            name="Мышь", category=cls.electronics, price="790.00"
        )
        cls.keyboard = Product.objects.create(
            name="Клавиатура", category=cls.electronics, price="1990.00"
        )
        Review.objects.create(product=cls.headphones, text="Хороший звук.", stars=5)
        Review.objects.create(product=cls.headphones, text="Короткий кабель.", stars=4)
        Review.objects.create(product=cls.mouse, text="Не работает.", stars=1)

    def test_product_list_includes_reviews_and_average_per_product(self):
        response = self.client.get(reverse("product-review-list"))
        self.assertEqual(response.status_code, 200)

        products = {product["id"]: product for product in response.json()}
        headphones = products[self.headphones.pk]
        self.assertEqual(headphones["rating"], 4.5)
        self.assertEqual(
            [(review["text"], review["stars"]) for review in headphones["reviews"]],
            [("Хороший звук.", 5), ("Короткий кабель.", 4)],
        )
        self.assertEqual(products[self.mouse.pk]["rating"], 1.0)
        self.assertEqual(products[self.keyboard.pk]["reviews"], [])
        self.assertIsNone(products[self.keyboard.pk]["rating"])

    def test_category_list_counts_products_including_empty_categories(self):
        response = self.client.get(reverse("category-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {
                category["id"]: category["products_count"]
                for category in response.json()
            },
            {self.electronics.pk: 3, self.books.pk: 0},
        )

    def test_model_validation_rejects_stars_outside_range(self):
        for stars in (0, 6):
            with self.subTest(stars=stars):
                with self.assertRaises(ValidationError) as error:
                    Review(product=self.mouse, text="Отзыв", stars=stars).full_clean()
                self.assertIn("stars", error.exception.message_dict)

    def test_database_rejects_stars_outside_range(self):
        for stars in (0, 6):
            with self.subTest(stars=stars):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    Review.objects.create(product=self.mouse, text="Отзыв", stars=stars)
