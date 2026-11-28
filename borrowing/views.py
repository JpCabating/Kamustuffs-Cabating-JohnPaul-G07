from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from items.models import Item

from .forms import BorrowRequestForm
from .models import BorrowRequest


@login_required
def request_item(request, pk):

    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied

    item = get_object_or_404(Item, pk=pk)

    if item.owner == request.user:
        messages.error(
            request, "You cannot borrow your own item."
        )
        return redirect("items:detail", pk=pk)

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request, "This item is currently unavailable."
        )
        return redirect("items:detail", pk=pk)

    existing = BorrowRequest.objects.filter(
        item=item,
        borrower=request.user,
        status__in=[
            BorrowRequest.Status.PENDING,
            BorrowRequest.Status.ACCEPTED,
            BorrowRequest.Status.BORROWED,
        ]
    ).exists()

    if existing:
        messages.error(
            request, "You already have an active request."
        )
        return redirect("borrowing:my_requests")

    if request.method == "POST":
        form = BorrowRequestForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    locked_item = Item.objects.select_for_update().get(pk=pk)

                    if locked_item.status != Item.Status.AVAILABLE:
                        messages.error(request, "Item is unavailable.")
                        return redirect("items:detail", pk=pk)

                    borrow_request = form.save(commit=False)
                    borrow_request.item = locked_item
                    borrow_request.borrower = request.user
                    borrow_request.save()

            except IntegrityError:
                messages.error(request, "An active request already exists.")
                return redirect("borrowing:my_requests")

            messages.success(
                request, "Borrow request sent successfully."
            )

            return redirect("borrowing:my_requests")
    else:
        form = BorrowRequestForm()

    return render(
        request,
        "borrowing/request.html",
        {"form": form, "item": item}
    )


@login_required
def my_requests(request):

    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied

    requests = BorrowRequest.objects.filter(
        borrower=request.user
    ).select_related("item", "item__owner")

    return render(
        request,
        "borrowing/my_requests.html",
        {"requests": requests}
    )


@login_required
def incoming_requests(request):

    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied

    requests = BorrowRequest.objects.filter(
        item__owner=request.user
    ).select_related("item", "borrower")

    return render(
        request,
        "borrowing/incoming.html",
        {"requests": requests}
    )


@login_required
@require_POST
def update_request(request, pk, action):

    if request.user.role != User.Role.MEMBER:
        raise PermissionDenied

    Status = BorrowRequest.Status

    try:
        with transaction.atomic():

            record = get_object_or_404(
                BorrowRequest, pk=pk
            )

            item = get_object_or_404(
                Item.objects.select_for_update(),
                pk=record.item_id
            )

            record = get_object_or_404(
                BorrowRequest.objects.select_for_update(),
                pk=pk
            )

            if action == "cancel":

                if record.borrower_id != request.user.id:
                    raise PermissionDenied

                destination = "borrowing:my_requests"

                if record.status not in [
                    Status.PENDING,
                    Status.ACCEPTED
                ]:
                    messages.error(request, "Cannot cancel this request.")
                    return redirect(destination)

                if record.status == Status.ACCEPTED:
                    item.status = Item.Status.AVAILABLE

                record.status = Status.CANCELLED

            else:

                if item.owner_id != request.user.id:
                    raise PermissionDenied

                destination = "borrowing:incoming"

                if action == "accept":

                    if (
                        record.status != Status.PENDING
                        or item.status != Item.Status.AVAILABLE
                        or record.due_date <= timezone.localdate()
                    ):
                        messages.error(request, "Request cannot be accepted.")
                        return redirect(destination)

                    record.status = Status.ACCEPTED
                    item.status = Item.Status.RESERVED

                    BorrowRequest.objects.filter(
                        item=item,
                        status=Status.PENDING
                    ).exclude(pk=pk).update(
                        status=Status.DECLINED,
                        updated_at=timezone.now()
                    )

                elif action == "decline":

                    if record.status != Status.PENDING:
                        messages.error(request, "Invalid request status.")
                        return redirect(destination)

                    record.status = Status.DECLINED

                elif action == "pickup":

                    if (
                        record.status != Status.ACCEPTED
                        or item.status != Item.Status.RESERVED
                    ):
                        messages.error(request, "Invalid pickup request.")
                        return redirect(destination)

                    record.status = Status.BORROWED
                    record.pickup_date = timezone.now()
                    item.status = Item.Status.BORROWED

                elif action == "return":

                    if (
                        record.status != Status.BORROWED
                        or item.status != Item.Status.BORROWED
                    ):
                        messages.error(request, "Invalid return request.")
                        return redirect(destination)

                    record.status = Status.RETURNED
                    record.returned_at = timezone.now()
                    item.status = Item.Status.AVAILABLE

                else:
                    messages.error(request, "Invalid action.")
                    return redirect(destination)

            record.save()
            item.save(update_fields=["status", "updated_at"])

    except IntegrityError:
        messages.error(
            request, "Transaction conflict. Please try again."
        )
        return redirect("borrowing:my_requests" if action == "cancel"
                        else "borrowing:incoming")

    messages.success(
        request, "Transaction updated successfully."
    )

    return redirect(destination)