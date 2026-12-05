from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import BorrowRequest, Conversation


@receiver(post_save, sender=BorrowRequest)
def create_conversation(sender, instance, created, raw, using, **kwargs):
    if created and not raw:
        Conversation.objects.using(using).create(borrow_request_id=instance.pk)
