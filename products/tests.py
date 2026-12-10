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


class CatalogWriteTests(APITestCase):
    def test_create_update_and_delete_category(self):
        response = self.client.post(
            reverse("category-list"), {"name": "Музыка"}, format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["products_count"], 0)
        url = reverse("category-detail", kwargs={"id": response.data["id"]})

        response = self.client.patch(url, {"name": "Инструменты"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.client.get(url).data["name"], "Инструменты")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_create_update_and_delete_product(self):
        category = Category.objects.create(name="Электроника")
        response = self.client.post(
            reverse("product-list"),
            {"name": "Мышь", "price": "790.00", "category": category.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        product_id = response.data["id"]
        url = reverse("product-detail", kwargs={"id": product_id})
        self.assertEqual(
            self.client.get(reverse("product-list")).data[0]["id"], product_id
        )

        response = self.client.put(
            url,
            {"name": "Мышь", "price": "890.00", "category": category.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.client.get(url).data["price"], "890.00")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_create_update_and_delete_review(self):
        category = Category.objects.create(name="Электроника")
        product = Product.objects.create(name="Мышь", price="790.00", category=category)
        response = self.client.post(
            reverse("review-list"),
            {"product": product.pk, "text": "Удобная мышь.", "stars": 4},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        review_id = response.data["id"]
        url = reverse("review-detail", kwargs={"id": review_id})
        self.assertEqual(
            self.client.get(reverse("review-list")).data[0]["id"], review_id
        )

        response = self.client.patch(url, {"stars": 5}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.client.get(url).data["stars"], 5)
        self.assertEqual(
            self.client.get(reverse("product-review-list")).data[0]["rating"], 5
        )
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertIsNone(
            self.client.get(reverse("product-review-list")).data[0]["rating"]
        )
