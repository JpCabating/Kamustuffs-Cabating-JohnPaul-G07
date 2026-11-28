from django.conf import settings
from django.db import models
from items.models import Item


class BorrowRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"
        BORROWED = "borrowed", "Borrowed"
        RETURNED = "returned", "Returned"
        CANCELLED = "cancelled", "Cancelled"

    item = models.ForeignKey(
        Item,
        on_delete=models.PROTECT,
        related_name="borrow_requests"
    )

    borrower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="borrow_requests"
    )

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    request_date = models.DateTimeField(
        auto_now_add=True
    )

    due_date = models.DateField()

    pickup_date = models.DateTimeField(
        null=True,
        blank=True
    )

    returned_at = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-request_date"]

        constraints = [
            models.UniqueConstraint(
                fields=["item"],
                condition=models.Q(
                    status__in=["accepted", "borrowed"]
                ),
                name="unique_active_item_loan"
            ),
            models.UniqueConstraint(
                fields=["item", "borrower"],
                condition=models.Q(
                    status__in=[
                        "pending",
                        "accepted",
                        "borrowed"
                    ]
                ),
                name="unique_active_borrower_request"
            ),
        ]

    def __str__(self):
        return (
            f"{self.borrower.username} - "
            f"{self.item.name} - "
            f"{self.get_status_display()}"
        )