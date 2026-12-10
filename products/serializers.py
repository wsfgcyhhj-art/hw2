from django.http import QueryDict
from rest_framework import serializers

from .models import Category, Product, Review


class CatalogSerializer(serializers.ModelSerializer):
    def to_internal_value(self, data):
        values = super().to_internal_value(data)
        writable_fields = {
            name for name, field in self.fields.items() if not field.read_only
        }
        if isinstance(data, QueryDict):
            writable_fields.add("csrfmiddlewaretoken")
        invalid_fields = data.keys() - writable_fields
        if invalid_fields:
            raise serializers.ValidationError(
                {
                    name: "Неизвестное поле или поле доступно только для чтения."
                    for name in sorted(invalid_fields)
                }
            )
        return values

    def validate(self, attrs):
        if self.partial and not attrs:
            raise serializers.ValidationError("Укажите хотя бы одно поле.")
        return attrs


class CategorySerializer(CatalogSerializer):
    products_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ("id", "name", "products_count")


class ReviewSerializer(CatalogSerializer):
    class Meta:
        model = Review
        fields = ("id", "text", "stars")


class ReviewDetailSerializer(ReviewSerializer):
    class Meta(ReviewSerializer.Meta):
        fields = (*ReviewSerializer.Meta.fields, "product")


class ProductSerializer(CatalogSerializer):
    class Meta:
        model = Product
        fields = ("id", "name", "description", "price", "category")
        extra_kwargs = {"price": {"min_value": 0}}


class ProductReviewSerializer(ProductSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)
    rating = serializers.FloatField(read_only=True, allow_null=True)

    class Meta(ProductSerializer.Meta):
        fields = (*ProductSerializer.Meta.fields, "reviews", "rating")
