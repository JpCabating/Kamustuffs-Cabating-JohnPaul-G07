from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model

from items.models import Category, Item
from .models import BorrowRequest


User = get_user_model()


class BorrowingTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="TestPassword123!",
            role=User.Role.MEMBER
        )

        self.borrower = User.objects.create_user(
            username="borrower",
            email="borrower@example.com",
            password="TestPassword123!",
            role=User.Role.MEMBER
        )

        self.other_member = User.objects.create_user(
            username="outsider",
            email="outsider@example.com",
            password="TestPassword123!",
            role=User.Role.MEMBER
        )

        self.category = Category.objects.create(
            name="Books"
        )

        self.item = Item.objects.create(
            owner=self.owner,
            category=self.category,
            name="Programming Book",
            description="Available for borrowing",
            status=Item.Status.AVAILABLE
        )

        self.future_date = (
            timezone.localdate() + timedelta(days=7)
        )

    def create_borrow_request(self):
        return BorrowRequest.objects.create(
            item=self.item,
            borrower=self.borrower,
            message="For studying",
            due_date=self.future_date,
            status=BorrowRequest.Status.PENDING
        )

    def test_valid_borrow_request(self):
        self.client.force_login(self.borrower)

        response = self.client.post(
            reverse(
                "borrowing:request",
                kwargs={"pk": self.item.pk}
            ),
            {
                "message": "For studying",
                "due_date": self.future_date,
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            BorrowRequest.objects.filter(
                item=self.item,
                borrower=self.borrower,
                status=BorrowRequest.Status.PENDING
            ).exists()
        )

    def test_past_due_date_rejected(self):
        self.client.force_login(self.borrower)

        response = self.client.post(
            reverse(
                "borrowing:request",
                kwargs={"pk": self.item.pk}
            ),
            {
                "message": "Invalid date",
                "due_date": (
                    timezone.localdate()
                    - timedelta(days=1)
                ),
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            BorrowRequest.objects.count(),
            0
        )

    def test_cannot_borrow_own_item(self):
        self.client.force_login(self.owner)

        self.client.post(
            reverse(
                "borrowing:request",
                kwargs={"pk": self.item.pk}
            ),
            {
                "message": "Own item",
                "due_date": self.future_date,
            }
        )

        self.assertEqual(
            BorrowRequest.objects.count(),
            0
        )

    def test_duplicate_request_rejected(self):
        self.create_borrow_request()

        self.client.force_login(self.borrower)

        self.client.post(
            reverse(
                "borrowing:request",
                kwargs={"pk": self.item.pk}
            ),
            {
                "message": "Duplicate request",
                "due_date": self.future_date,
            }
        )

        self.assertEqual(
            BorrowRequest.objects.count(),
            1
        )

    def test_unauthorized_transaction_update(self):
        record = self.create_borrow_request()

        self.client.force_login(self.other_member)

        response = self.client.post(
            reverse(
                "borrowing:update",
                kwargs={
                    "pk": record.pk,
                    "action": "accept",
                }
            )
        )

        self.assertEqual(response.status_code, 403)

        record.refresh_from_db()

        self.assertEqual(
            record.status,
            BorrowRequest.Status.PENDING
        )

    def test_transaction_update_requires_post(self):
        record = self.create_borrow_request()

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                "borrowing:update",
                kwargs={
                    "pk": record.pk,
                    "action": "accept",
                }
            )
        )

        self.assertEqual(response.status_code, 405)

        record.refresh_from_db()

        self.assertEqual(
            record.status,
            BorrowRequest.Status.PENDING
        )

    def test_complete_borrowing_lifecycle(self):
        record = self.create_borrow_request()

        self.client.force_login(self.owner)

        actions = [
            (
                "accept",
                BorrowRequest.Status.ACCEPTED,
                Item.Status.RESERVED
            ),
            (
                "pickup",
                BorrowRequest.Status.BORROWED,
                Item.Status.BORROWED
            ),
            (
                "return",
                BorrowRequest.Status.RETURNED,
                Item.Status.AVAILABLE
            ),
        ]

        for action, request_status, item_status in actions:

            response = self.client.post(
                reverse(
                    "borrowing:update",
                    kwargs={
                        "pk": record.pk,
                        "action": action,
                    }
                )
            )

            self.assertEqual(response.status_code, 302)

            record.refresh_from_db()
            self.item.refresh_from_db()

            self.assertEqual(
                record.status,
                request_status
            )

            self.assertEqual(
                self.item.status,
                item_status
            )

        self.assertIsNotNone(record.pickup_date)
        self.assertIsNotNone(record.returned_at)