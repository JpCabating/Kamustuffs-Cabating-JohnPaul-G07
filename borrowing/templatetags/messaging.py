from django import template

from borrowing.models import Message

register = template.Library()


@register.simple_tag
def unread_message_count(user):
    return Message.unread_for(user).count()
