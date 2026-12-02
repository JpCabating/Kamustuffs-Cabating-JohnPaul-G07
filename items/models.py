from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Item(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_items"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="items"
    )

    name = models.CharField(max_length=150)
    description = models.TextField()

    photo = models.ImageField(
        upload_to="items/",
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    status__in=[
                        "available",
                        "reserved",
                        "borrowed",
                    ]
                ),
                name="valid_item_status"
            ),
            models.CheckConstraint(
                condition=~models.Q(name=""),
                name="item_name_not_empty"
            ),
            models.CheckConstraint(
                condition=~models.Q(description=""),
                name="item_description_not_empty"
            ),
        ]

    def __str__(self):
        return self.name