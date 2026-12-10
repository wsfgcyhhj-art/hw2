from django.contrib import admin

from .models import Category, Product, Review

admin.site.register([Category, Product, Review])
