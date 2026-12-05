from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import render

from items.models import Item, Category
from borrowing.models import BorrowRequest


User = get_user_model()


@login_required
def home(request):

    if request.user.role == User.Role.ADMIN:

        # User statistics
        total_users = User.objects.count()

        total_members = User.objects.filter(
            role=User.Role.MEMBER
        ).count()

        total_admins = User.objects.filter(
            role=User.Role.ADMIN
        ).count()

        inactive_users = User.objects.filter(
            is_active=False
        ).count()

        # Item statistics
        total_items = Item.objects.count()

        available_items = Item.objects.filter(
            status=Item.Status.AVAILABLE
        ).count()

        reserved_items = Item.objects.filter(
            status=Item.Status.RESERVED
        ).count()

        borrowed_items = Item.objects.filter(
            status=Item.Status.BORROWED
        ).count()

        # Borrowing statistics
        pending_requests = BorrowRequest.objects.filter(
            status=BorrowRequest.Status.PENDING
        ).count()

        active_transactions = BorrowRequest.objects.filter(
            status__in=[
                BorrowRequest.Status.ACCEPTED,
                BorrowRequest.Status.BORROWED,
            ]
        ).count()

        completed_transactions = BorrowRequest.objects.filter(
            status=BorrowRequest.Status.RETURNED
        ).count()

        # Items by category
        categories = list(
            Category.objects.annotate(
                item_count=Count("items")
            ).order_by("name")
        )

        category_labels = [
            category.name for category in categories
        ]

        category_counts = [
            category.item_count for category in categories
        ]

        # Transaction status distribution
        transaction_counts = {
            row["status"]: row["total"]
            for row in BorrowRequest.objects.values(
                "status"
            ).annotate(
                total=Count("id")
            )
        }

        transaction_labels = [
            label
            for value, label in BorrowRequest.Status.choices
        ]

        transaction_data = [
            transaction_counts.get(value, 0)
            for value, label in BorrowRequest.Status.choices
        ]

        # Recent borrowing transactions
        recent_transactions = (
            BorrowRequest.objects.select_related(
                "item",
                "item__owner",
                "borrower"
            ).order_by("-request_date")[:10]
        )

        # Dashboard context
        context = {
            "total_users": total_users,
            "total_students": total_members,
            "total_admins": total_admins,
            "suspended_users": inactive_users,

            "total_items": total_items,
            "available_items": available_items,
            "reserved_items": reserved_items,
            "borrowed_items": borrowed_items,

            "pending_requests": pending_requests,
            "active_transactions": active_transactions,
            "completed_transactions": completed_transactions,

            "availability_labels": [
                "Available",
                "Reserved",
                "Borrowed",
            ],

            "availability_data": [
                available_items,
                reserved_items,
                borrowed_items,
            ],

            "category_labels": category_labels,
            "category_counts": category_counts,

            "transaction_labels": transaction_labels,
            "transaction_data": transaction_data,

            "category_breakdown": [
                (category.name, category.item_count) for category in categories
            ],
            "transaction_breakdown": list(zip(transaction_labels, transaction_data)),
            "transaction_total": sum(transaction_data),

            "recent_transactions": recent_transactions,

            "recent_users": User.objects.order_by(
                "-date_joined"
            )[:5],
        }

        return render(
            request,
            "dashboard/admin.html",
            context
        )

    elif request.user.role == User.Role.MEMBER:

        current_statuses = (
            BorrowRequest.Status.PENDING,
            BorrowRequest.Status.ACCEPTED,
            BorrowRequest.Status.BORROWED,
        )
        current_requests = BorrowRequest.objects.filter(
            status__in=current_statuses,
        ).select_related("item", "item__owner", "borrower")

        return render(
            request,
            "dashboard/student.html",
            {
                "outgoing": current_requests.filter(borrower=request.user)[:5],
                "incoming": current_requests.filter(item__owner=request.user)[:5],
            },
        )

    raise PermissionDenied
