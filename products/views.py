from django.db.models import Avg, Count
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)

from .models import Category, Product, Review
from .serializers import (
    CategorySerializer,
    ProductReviewSerializer,
    ProductSerializer,
    ReviewDetailSerializer,
)

categories = Category.objects.annotate(products_count=Count("products")).order_by("id")


class CategoryListView(ListCreateAPIView):
    queryset = categories
    serializer_class = CategorySerializer


class CategoryDetailView(RetrieveUpdateDestroyAPIView):
    queryset = categories
    serializer_class = CategorySerializer
    lookup_url_kwarg = "id"


class ProductListView(ListCreateAPIView):
    queryset = Product.objects.order_by("id")
    serializer_class = ProductSerializer


class ProductDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_url_kwarg = "id"


class ProductReviewListView(ListAPIView):
    queryset = (
        Product.objects.annotate(rating=Avg("reviews__stars"))
        .prefetch_related("reviews")
        .order_by("id")
    )
    serializer_class = ProductReviewSerializer


class ReviewListView(ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewDetailSerializer


class ReviewDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewDetailSerializer
    lookup_url_kwarg = "id"
