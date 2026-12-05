from django import forms
from django.db import transaction
from django.db.models import Count, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from accounts.decorators import role_required
from accounts.models import User
from .models import BorrowRequest, Conversation, Message


class MessageForm(forms.Form):
    content = forms.CharField(
        label="Message",
        max_length=Message.MAX_LENGTH,
        widget=forms.Textarea(attrs={"rows": 3}),
    )


def participant_conversations(user):
    return Conversation.objects.for_participant(user).select_related(
        "borrow_request__borrower", "borrow_request__item__owner"
    )


def thread_context(thread, user):
    record = thread.borrow_request
    history = list(thread.messages.select_related("sender").order_by("pk"))
    return {
        "thread": thread,
        "record": record,
        "participant": record.item.owner if record.borrower_id == user.pk else record.borrower,
        "history": history,
        "last_message": history[-1].pk if history else 0,
        "has_unread": any(message.sender_id != user.pk and not message.read_at for message in history),
    }


def inbox_threads(user):
    latest = Message.objects.filter(conversation=OuterRef("pk")).order_by("-pk")
    return participant_conversations(user).annotate(
        latest_content=Subquery(latest.values("content")[:1]),
        latest_at=Subquery(latest.values("created_at")[:1]),
        unread=Count(
            "messages",
            filter=Q(messages__read_at__isnull=True) & ~Q(messages__sender=user),
        ),
        activity_at=Coalesce("latest_at", "borrow_request__request_date"),
    ).order_by("-activity_at", "-pk")


@never_cache
@role_required(User.Role.MEMBER)
@require_safe
def inbox(request):
    return render(request, "messaging/inbox.html", {"threads": inbox_threads(request.user)})


@never_cache
@role_required(User.Role.MEMBER)
@require_http_methods(["GET", "POST"])
def conversation(request, pk):
    thread = get_object_or_404(participant_conversations(request.user), borrow_request_id=pk)
    form = MessageForm(request.POST if request.method == "POST" else None)
    status = 200
    if request.method == "POST":
        # Borrowing status transitions lock this same row.
        with transaction.atomic():
            record = BorrowRequest.objects.select_for_update().get(pk=pk)
            thread.borrow_request.status = record.status
            if not thread.is_open:
                status = 409
            elif form.is_valid():
                thread.messages.create(sender=request.user, content=form.cleaned_data["content"])
                return redirect("borrowing:conversation", pk=pk)
            else:
                status = 400
    return render(
        request, "messaging/conversation.html",
        {**thread_context(thread, request.user), "form": form, "threads": inbox_threads(request.user)},
        status=status,
    )


@never_cache
@role_required(User.Role.MEMBER)
@require_safe
def refresh(request, pk):
    thread = get_object_or_404(participant_conversations(request.user), borrow_request_id=pk)
    last_message = thread.messages.order_by("-pk").values_list("pk", flat=True).first() or 0
    if request.GET.get("last") == str(last_message) and request.GET.get("status") == thread.borrow_request.status:
        return HttpResponse(status=204)
    return render(request, "messaging/thread.html", thread_context(thread, request.user))


@never_cache
@role_required(User.Role.MEMBER)
@require_POST
def mark_read(request, pk):
    thread = get_object_or_404(participant_conversations(request.user), borrow_request_id=pk)
    try:
        through = forms.IntegerField(min_value=1, max_value=2**63 - 1).clean(request.POST.get("through"))
    except forms.ValidationError:
        return HttpResponseBadRequest()
    thread.messages.filter(pk__lte=through, read_at__isnull=True).exclude(
        sender=request.user
    ).update(read_at=timezone.now())
    if request.headers.get("Accept") == "application/json":
        return JsonResponse({"unread": Message.unread_for(request.user).count()})
    return redirect("borrowing:conversation", pk=pk)
