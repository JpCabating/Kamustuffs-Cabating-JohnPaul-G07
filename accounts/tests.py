from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model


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