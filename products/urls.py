from django.urls import path

from .views import CategoryListView, ProductReviewListView

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path(
        "products/reviews/", ProductReviewListView.as_view(), name="product-review-list"
    ),
]
