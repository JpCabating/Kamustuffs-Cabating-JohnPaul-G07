from django.contrib import admin
from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "owner",
        "status",
        "created_at",
    )
    list_filter = ("status", "category")
    search_fields = ("name", "description", "owner__username")
    readonly_fields = (
    "created_at",
    "updated_at",
    "status",
    "owner",
)

def has_add_permission(self, request):
    return False