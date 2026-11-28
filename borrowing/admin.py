from django.contrib import admin
from .models import BorrowRequest


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):

    list_display = (
        "item",
        "borrower",
        "status",
        "request_date",
        "due_date",
    )

    list_filter = ("status", "request_date")

    search_fields = (
        "item__name",
        "borrower__username",
    )

    readonly_fields = (
        "item",
        "borrower",
        "message",
        "status",
        "request_date",
        "due_date",
        "pickup_date",
        "returned_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False