from django.contrib import admin
from .models import Product, QuizSubmission


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "budget_tier", "is_active")
    list_filter = ("type", "budget_tier", "is_active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(QuizSubmission)
class QuizSubmissionAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at")
    readonly_fields = ("answers", "results", "created_at")
