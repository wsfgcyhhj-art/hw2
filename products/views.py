from django.db.models import Avg, Count
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView, ListCreateAPIView, get_object_or_404
from rest_framework.response import Response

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


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def category_detail(request, id):
    category = get_object_or_404(categories, pk=id)
    if request.method == "GET":
        return Response(CategorySerializer(category).data)
    if request.method == "DELETE":
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = CategorySerializer(
        category, data=request.data, partial=request.method == "PATCH"
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(["GET", "POST"])
def product_list(request):
    if request.method == "GET":
        products = Product.objects.order_by("id")
        return Response(ProductSerializer(products, many=True).data)

    serializer = ProductSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def product_detail(request, id):
    product = get_object_or_404(Product, pk=id)
    if request.method == "GET":
        return Response(ProductSerializer(product).data)
    if request.method == "DELETE":
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = ProductSerializer(
        product, data=request.data, partial=request.method == "PATCH"
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


class ProductReviewListView(ListAPIView):
    queryset = (
        Product.objects.annotate(rating=Avg("reviews__stars"))
        .prefetch_related("reviews")
        .order_by("id")
    )
    serializer_class = ProductReviewSerializer


@api_view(["GET", "POST"])
def review_list(request):
    if request.method == "GET":
        reviews = Review.objects.all()
        return Response(ReviewDetailSerializer(reviews, many=True).data)

    serializer = ReviewDetailSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
def review_detail(request, id):
    review = get_object_or_404(Review, pk=id)
    if request.method == "GET":
        return Response(ReviewDetailSerializer(review).data)
    if request.method == "DELETE":
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = ReviewDetailSerializer(
        review, data=request.data, partial=request.method == "PATCH"
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)
