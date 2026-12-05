from datetime import date

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from borrowing.models import BorrowRequest
from items.models import Category, Item


User = get_user_model()


class AccountTests(TestCase):

    def setUp(self):
        self.member = User.objects.create_user(
            username="testmember",
            email="member@example.com",
            password="TestPassword123!",
            first_name="Test",
            last_name="Member",
            role=User.Role.MEMBER
        )

    def test_valid_registration(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newmember",
                "first_name": "New",
                "last_name": "Member",
                "email": "newmember@example.com",
                "password1": "SecurePassword123!",
                "password2": "SecurePassword123!",
            }
        )

        self.assertRedirects(
            response,
            reverse("accounts:login")
        )

        user = User.objects.get(username="newmember")

        self.assertEqual(user.role, User.Role.MEMBER)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_staff)

    def test_duplicate_email_registration(self):
        self.client.post(
            reverse("accounts:register"),
            {
                "username": "duplicate",
                "first_name": "Duplicate",
                "last_name": "Member",
                "email": self.member.email,
                "password1": "SecurePassword123!",
                "password2": "SecurePassword123!",
            }
        )

        self.assertFalse(
            User.objects.filter(
                username="duplicate"
            ).exists()
        )

    def test_valid_login(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "testmember",
                "password": "TestPassword123!",
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            "_auth_user_id",
            self.client.session
        )

    def test_profile_requires_login(self):
        response = self.client.get(
            reverse("accounts:profile")
        )

        self.assertEqual(response.status_code, 302)

    def test_profile_username_change_updates_login(self):
        self.client.force_login(self.member)

        response = self.client.post(reverse("accounts:profile"), {
            "username": "updatedmember",
            "first_name": self.member.first_name,
            "last_name": self.member.last_name,
        })

        self.assertRedirects(response, reverse("accounts:profile"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.member.pk)
        self.member.refresh_from_db()
        self.assertEqual(self.member.username, "updatedmember")
        self.client.logout()
        self.assertFalse(self.client.login(
            username="testmember", password="TestPassword123!"
        ))
        self.assertTrue(self.client.login(
            username="updatedmember", password="TestPassword123!"
        ))

    def test_profile_rejects_another_accounts_username(self):
        User.objects.create_user(username="taken", email="taken@example.com")
        self.client.force_login(self.member)

        response = self.client.post(reverse("accounts:profile"), {
            "username": "TAKEN",
            "first_name": self.member.first_name,
            "last_name": self.member.last_name,
        })

        self.assertFormError(
            response.context["form"],
            "username",
            User._meta.get_field("username").error_messages["unique"],
        )
        self.member.refresh_from_db()
        self.assertEqual(self.member.username, "testmember")

    def test_profile_rejects_empty_and_invalid_usernames(self):
        self.client.force_login(self.member)
        for username, code in [("", "required"), ("two words!", "invalid")]:
            with self.subTest(username=username):
                response = self.client.post(reverse("accounts:profile"), {
                    "username": username,
                    "first_name": self.member.first_name,
                    "last_name": self.member.last_name,
                })
                errors = response.context["form"].errors.as_data()
                self.assertEqual(errors["username"][0].code, code)
                self.member.refresh_from_db()
                self.assertEqual(self.member.username, "testmember")

    def test_profile_rename_only_changes_current_account_and_preserves_records(self):
        other = User.objects.create_user(username="other", email="other@example.com")
        category = Category.objects.create(name="Equipment")
        owned_item = Item.objects.create(
            owner=self.member, category=category, name="Camera", description="Camera kit"
        )
        borrowed_item = Item.objects.create(
            owner=other, category=category, name="Tripod", description="Tripod kit"
        )
        outgoing = BorrowRequest.objects.create(
            item=borrowed_item, borrower=self.member, due_date=date(2030, 1, 1)
        )
        incoming = BorrowRequest.objects.create(
            item=owned_item, borrower=other, due_date=date(2030, 1, 1)
        )
        self.client.force_login(self.member)

        response = self.client.post(reverse("accounts:profile"), {
            "id": other.pk,
            "user_id": other.pk,
            "username": "renamedmember",
            "first_name": self.member.first_name,
            "last_name": self.member.last_name,
        })

        self.assertRedirects(response, reverse("accounts:profile"))
        other.refresh_from_db()
        self.assertEqual(other.username, "other")
        owned_item.refresh_from_db()
        self.assertEqual(owned_item.owner_id, self.member.pk)
        self.assertEqual(owned_item.owner.username, "renamedmember")
        outgoing.refresh_from_db()
        self.assertEqual(outgoing.borrower_id, self.member.pk)
        self.assertEqual(outgoing.borrower.username, "renamedmember")
        incoming.refresh_from_db()
        self.assertEqual(incoming.item_id, owned_item.pk)
        self.assertEqual(incoming.borrower_id, other.pk)

    def test_superuser_has_admin_role(self):
        admin = User.objects.create_superuser(
            username="testadmin",
            email="admin@example.com",
            password="AdminPassword123!"
        )

        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)

    def test_logout(self):
        self.client.force_login(self.member)

        response = self.client.post(
            reverse("accounts:logout")
        )

        self.assertEqual(response.status_code, 302)
        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )
