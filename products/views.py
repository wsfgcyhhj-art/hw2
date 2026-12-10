from django.db.models import Avg, Count
from rest_framework.generics import ListAPIView

from .models import Category, Product
from .serializers import CategorySerializer, ProductReviewSerializer


class CategoryListView(ListAPIView):
    queryset = Category.objects.annotate(products_count=Count("products")).order_by(
        "id"
    )
    serializer_class = CategorySerializer


class ProductReviewListView(ListAPIView):
    queryset = (
        Product.objects.annotate(rating=Avg("reviews__stars"))
        .prefetch_related("reviews")
        .order_by("id")
    )
    serializer_class = ProductReviewSerializer
