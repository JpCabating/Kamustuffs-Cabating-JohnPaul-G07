from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Category, Item


User = get_user_model()


class ItemTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="TestPassword123!",
            role=User.Role.MEMBER
        )

        self.other_member = User.objects.create_user(
            username="othermember",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.MEMBER
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.item = Item.objects.create(
            owner=self.owner,
            category=self.category,
            name="Calculator",
            description="Scientific calculator",
            status=Item.Status.AVAILABLE
        )

    def test_item_list_requires_login(self):
        response = self.client.get(
            reverse("items:list")
        )

        self.assertEqual(response.status_code, 302)

    def test_create_valid_item(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse("items:create"),
            {
                "name": "Laptop",
                "category": self.category.pk,
                "description": "Available laptop",
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Item.objects.filter(
                name="Laptop",
                owner=self.owner
            ).exists()
        )

    def test_invalid_item_creation(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse("items:create"),
            {
                "name": "",
                "category": self.category.pk,
                "description": "",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Item.objects.count(), 1)

    def test_cannot_edit_another_users_item(self):
        self.client.force_login(self.other_member)

        response = self.client.post(
            reverse(
                "items:update",
                kwargs={"pk": self.item.pk}
            ),
            {
                "name": "Unauthorized edit",
                "category": self.category.pk,
                "description": "Unauthorized change",
            }
        )

        self.assertEqual(response.status_code, 403)

        self.item.refresh_from_db()

        self.assertEqual(
            self.item.name,
            "Calculator"
        )

    def test_cannot_delete_another_users_item(self):
        self.client.force_login(self.other_member)

        response = self.client.post(
            reverse(
                "items:delete",
                kwargs={"pk": self.item.pk}
            )
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            Item.objects.filter(
                pk=self.item.pk
            ).exists()
        )

    def test_delete_get_does_not_remove_item(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                "items:delete",
                kwargs={"pk": self.item.pk}
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Item.objects.filter(
                pk=self.item.pk
            ).exists()
        )

    def test_invalid_item_id_returns_404(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                "items:detail",
                kwargs={"pk": 999999}
            )
        )

        self.assertEqual(response.status_code, 404)