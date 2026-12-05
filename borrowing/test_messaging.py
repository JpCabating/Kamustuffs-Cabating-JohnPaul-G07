from datetime import timedelta

from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from items.models import Category, Item
from .models import BorrowRequest, Conversation, Message


class MessagingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.borrower = User.objects.create_user(username="borrower", email="borrower@example.com")
        cls.owner = User.objects.create_user(username="owner", email="owner@example.com")
        cls.outsider = User.objects.create_user(username="outsider", email="outsider@example.com")
        cls.admin = User.objects.create_superuser(username="admin", email="admin@example.com")
        category = Category.objects.create(name="Equipment")
        cls.item = Item.objects.create(
            name="Camera", owner=cls.owner, category=category, description="Camera kit"
        )
        cls.due = timezone.localdate() + timedelta(days=7)
        cls.request = BorrowRequest.objects.create(
            item=cls.item, borrower=cls.borrower, due_date=cls.due
        )
        cls.thread = cls.request.conversation

    def route(self, name):
        return reverse(f"borrowing:{name}", args=[self.request.pk])

    def post_message(self, content, **extra):
        return self.client.post(self.route("conversation"), {"content": content, **extra})

    def test_conversation_created_once_with_borrow_request(self):
        self.assertEqual(self.thread.borrow_request_id, self.request.pk)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Conversation.objects.create(borrow_request=self.request)
        self.assertEqual(Conversation.objects.filter(borrow_request=self.request).count(), 1)

    def test_participants_exchange_and_retrieve_messages(self):
        self.client.force_login(self.borrower)
        response = self.post_message("  Meet at the library?  ", sender=self.owner.pk)
        self.assertRedirects(response, self.route("conversation"))
        sent = self.thread.messages.get()
        self.assertEqual((sent.sender_id, sent.content), (self.borrower.pk, "Meet at the library?"))
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.route("conversation")), sent.content)
        reply = self.post_message("<script>alert(1)</script>")
        self.assertRedirects(reply, self.route("conversation"))
        self.client.force_login(self.borrower)
        response = self.client.get(self.route("message_refresh"))
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_unread_tracking_and_get_does_not_mark_messages(self):
        self.client.force_login(self.owner)
        self.post_message("First")
        self.post_message("Second")
        first, second = self.thread.messages.order_by("pk")
        own = self.thread.messages.create(sender=self.borrower, content="My message")
        self.client.force_login(self.borrower)
        inbox = self.client.get(reverse("borrowing:messages"))
        thread = inbox.context["threads"][0]
        self.assertEqual((thread.latest_content, thread.unread), ("My message", 2))
        self.client.get(self.route("conversation"))
        self.client.get(self.route("message_refresh"))
        self.assertEqual(Message.unread_for(self.borrower).count(), 2)
        self.assertEqual(self.client.get(self.route("message_read")).status_code, 405)
        response = self.client.post(
            self.route("message_read"), {"through": first.pk}, HTTP_ACCEPT="application/json"
        )
        self.assertEqual(response.json(), {"unread": 1})
        first.refresh_from_db()
        second.refresh_from_db()
        own.refresh_from_db()
        self.assertIsNotNone(first.read_at)
        self.assertIsNone(second.read_at)
        self.assertIsNone(own.read_at)

    def test_unchanged_refresh_returns_no_content(self):
        self.client.force_login(self.borrower)
        response = self.client.get(self.route("message_refresh"), {"last": 0, "status": "pending"})
        self.assertEqual(response.status_code, 204)
        self.assertIn("no-store", response.headers["Cache-Control"])

    def test_outsiders_and_admins_cannot_open_or_mutate_threads(self):
        for user, status in ((self.outsider, 404), (self.admin, 403)):
            with self.subTest(role=user.role):
                self.client.force_login(user)
                for name in ("conversation", "message_refresh"):
                    self.assertEqual(self.client.get(self.route(name)).status_code, status)
                self.assertEqual(self.post_message("Private").status_code, status)
                self.assertEqual(
                    self.client.post(self.route("message_read"), {"through": 1}).status_code, status
                )
        self.client.logout()
        self.assertEqual(self.client.get(self.route("conversation")).status_code, 302)
        self.assertFalse(self.thread.messages.exists())

    def test_message_post_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.borrower)
        self.assertEqual(client.post(self.route("conversation"), {"content": "Hello"}).status_code, 403)
        self.assertEqual(client.post(self.route("message_read"), {"through": 1}).status_code, 403)

    def test_empty_and_oversized_messages_rejected(self):
        self.client.force_login(self.borrower)
        for content in ("", "  \n\t", "a" * 2001):
            with self.subTest(length=len(content)):
                self.assertEqual(self.post_message(content).status_code, 400)
        self.assertFalse(self.thread.messages.exists())
        self.assertEqual(self.post_message("a" * 2000).status_code, 302)

    def test_closed_conversations_preserve_history_and_reject_posts(self):
        self.client.force_login(self.borrower)
        self.post_message("Saved history")
        for status in (BorrowRequest.Status.CANCELLED, BorrowRequest.Status.DECLINED, BorrowRequest.Status.RETURNED):
            with self.subTest(status=status):
                BorrowRequest.objects.filter(pk=self.request.pk).update(status=status)
                self.assertContains(self.client.get(self.route("conversation")), "Saved history")
                self.assertEqual(self.post_message("Late message").status_code, 409)
        self.assertEqual(self.thread.messages.count(), 1)

    def test_borrowing_lifecycle_keeps_conversation(self):
        BorrowRequest.objects.filter(pk=self.request.pk).update(status=BorrowRequest.Status.CANCELLED)
        self.client.force_login(self.borrower)
        response = self.client.post(
            reverse("borrowing:request", args=[self.item.pk]), {"due_date": self.due}
        )
        self.assertRedirects(response, reverse("borrowing:my_requests"))
        record = BorrowRequest.objects.get(status=BorrowRequest.Status.PENDING)
        thread = record.conversation
        self.client.force_login(self.owner)
        for action in ("accept", "pickup"):
            self.assertRedirects(
                self.client.post(reverse("borrowing:update", args=[record.pk, action])),
                reverse("borrowing:incoming"),
            )
        url = reverse("borrowing:conversation", args=[record.pk])
        self.assertRedirects(self.client.post(url, {"content": "Return at noon"}), url)
        self.assertRedirects(
            self.client.post(reverse("borrowing:update", args=[record.pk, "return"])),
            reverse("borrowing:incoming"),
        )
        record.refresh_from_db()
        self.assertEqual(record.status, BorrowRequest.Status.RETURNED)
        self.assertEqual(record.conversation.pk, thread.pk)
        self.assertContains(self.client.get(url), "Return at noon")
        self.assertEqual(self.client.post(url, {"content": "Closed"}).status_code, 409)
