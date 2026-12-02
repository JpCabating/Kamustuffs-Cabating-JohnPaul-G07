from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import (
    require_POST,
    require_safe,
    require_http_methods,
)

from accounts.decorators import role_required
from accounts.models import User
from items.models import Item

from .forms import BorrowRequestForm
from .models import BorrowRequest


# Send a borrow request
@role_required(User.Role.MEMBER)
@require_http_methods(["GET", "POST"])
def request_item(request, pk):

    item = get_object_or_404(
        Item.objects.select_related("owner", "category"),
        pk=pk
    )

    if item.owner_id == request.user.id:
        messages.error(
            request,
            "You cannot borrow your own item."
        )
        return redirect("items:detail", pk=pk)

    if item.status != Item.Status.AVAILABLE:
        messages.error(
            request,
            "This item is currently unavailable."
        )
        return redirect("items:detail", pk=pk)

    active_statuses = [
        BorrowRequest.Status.PENDING,
        BorrowRequest.Status.ACCEPTED,
        BorrowRequest.Status.BORROWED,
    ]

    existing = BorrowRequest.objects.filter(
        item=item,
        borrower=request.user,
        status__in=active_statuses
    ).exists()

    if existing:
        messages.error(
            request,
            "You already have an active request."
        )
        return redirect("borrowing:my_requests")

    if request.method == "POST":

        form = BorrowRequestForm(request.POST)

        if form.is_valid():

            try:
                with transaction.atomic():

                    locked_item = get_object_or_404(
                        Item.objects.select_for_update(),
                        pk=pk
                    )

                    if locked_item.owner_id == request.user.id:
                        messages.error(
                            request,
                            "You cannot borrow your own item."
                        )
                        return redirect("items:detail", pk=pk)

                    if locked_item.status != Item.Status.AVAILABLE:
                        messages.error(
                            request,
                            "This item is no longer available."
                        )
                        return redirect("items:detail", pk=pk)

                    if BorrowRequest.objects.filter(
                        item=locked_item,
                        borrower=request.user,
                        status__in=active_statuses
                    ).exists():

                        messages.error(
                            request,
                            "You already have an active request."
                        )
                        return redirect("borrowing:my_requests")

                    borrow_request = form.save(commit=False)
                    borrow_request.item = locked_item
                    borrow_request.borrower = request.user
                    borrow_request.status = BorrowRequest.Status.PENDING
                    borrow_request.save()

            except IntegrityError:

                messages.error(
                    request,
                    "Unable to submit the request due to a transaction conflict."
                )

                return redirect("borrowing:my_requests")

            messages.success(
                request,
                "Borrow request sent successfully."
            )

            return redirect("borrowing:my_requests")

        else:
            messages.error(
                request,
                "Please correct the errors below."
            )

    else:
        form = BorrowRequestForm()

    return render(
        request,
        "borrowing/request.html",
        {
            "form": form,
            "item": item,
        }
    )


# Display the member's borrowing requests
@role_required(User.Role.MEMBER)
@require_safe
def my_requests(request):

    requests = BorrowRequest.objects.filter(
        borrower=request.user
    ).select_related(
        "item",
        "item__owner",
        "item__category"
    )

    return render(
        request,
        "borrowing/my_requests.html",
        {"requests": requests}
    )


# Display incoming requests for the member's items
@role_required(User.Role.MEMBER)
@require_safe
def incoming_requests(request):

    requests = BorrowRequest.objects.filter(
        item__owner=request.user
    ).select_related(
        "item",
        "borrower",
        "item__category"
    )

    return render(
        request,
        "borrowing/incoming.html",
        {"requests": requests}
    )


# Handle borrowing transaction status changes
@role_required(User.Role.MEMBER)
@require_POST
def update_request(request, pk, action):

    Status = BorrowRequest.Status

    destination = (
        "borrowing:my_requests"
        if action == "cancel"
        else "borrowing:incoming"
    )

    try:
        with transaction.atomic():

            record = get_object_or_404(
                BorrowRequest,
                pk=pk
            )

            item = get_object_or_404(
                Item.objects.select_for_update(),
                pk=record.item_id
            )

            record = get_object_or_404(
                BorrowRequest.objects.select_for_update(),
                pk=pk
            )

            # Borrower cancels a request
            if action == "cancel":

                if record.borrower_id != request.user.id:
                    raise PermissionDenied

                if record.status not in [
                    Status.PENDING,
                    Status.ACCEPTED
                ]:

                    messages.error(
                        request,
                        "This request cannot be cancelled."
                    )

                    return redirect(destination)

                if record.status == Status.ACCEPTED:

                    if item.status != Item.Status.RESERVED:
                        messages.error(
                            request,
                            "Item status conflict. Cannot cancel request."
                        )
                        return redirect(destination)

                    item.status = Item.Status.AVAILABLE

                record.status = Status.CANCELLED

                success_message = (
                    "Borrow request cancelled successfully."
                )

            # Item owner manages incoming requests
            else:

                if item.owner_id != request.user.id:
                    raise PermissionDenied

                # Accept a borrow request
                if action == "accept":

                    if (
                        record.status != Status.PENDING
                        or item.status != Item.Status.AVAILABLE
                        or record.due_date <= timezone.localdate()
                    ):

                        messages.error(
                            request,
                            "This request cannot be accepted."
                        )

                        return redirect(destination)

                    record.status = Status.ACCEPTED
                    item.status = Item.Status.RESERVED

                    # Decline other pending requests
                    BorrowRequest.objects.filter(
                        item=item,
                        status=Status.PENDING
                    ).exclude(
                        pk=pk
                    ).update(
                        status=Status.DECLINED,
                        updated_at=timezone.now()
                    )

                    success_message = (
                        "Borrow request accepted successfully."
                    )

                # Decline a borrow request
                elif action == "decline":

                    if record.status != Status.PENDING:

                        messages.error(
                            request,
                            "Only pending requests can be declined."
                        )

                        return redirect(destination)

                    record.status = Status.DECLINED

                    success_message = (
                        "Borrow request declined successfully."
                    )

                # Confirm item pickup
                elif action == "pickup":

                    if (
                        record.status != Status.ACCEPTED
                        or item.status != Item.Status.RESERVED
                    ):

                        messages.error(
                            request,
                            "Invalid pickup request."
                        )

                        return redirect(destination)

                    record.status = Status.BORROWED
                    record.pickup_date = timezone.now()
                    item.status = Item.Status.BORROWED

                    success_message = (
                        "Item pickup confirmed successfully."
                    )

                # Confirm item return
                elif action == "return":

                    if (
                        record.status != Status.BORROWED
                        or item.status != Item.Status.BORROWED
                        or record.pickup_date is None
                    ):

                        messages.error(
                            request,
                            "Invalid return request."
                        )

                        return redirect(destination)

                    record.status = Status.RETURNED
                    record.returned_at = timezone.now()
                    item.status = Item.Status.AVAILABLE

                    success_message = (
                        "Item returned successfully."
                    )

                # Reject invalid actions
                else:

                    messages.error(
                        request,
                        "Invalid transaction action."
                    )

                    return redirect(destination)

            # Save both records atomically
            record.save()

            item.save(
                update_fields=[
                    "status",
                    "updated_at"
                ]
            )

    except IntegrityError:

        messages.error(
            request,
            "Transaction conflict. Please try again."
        )

        return redirect(destination)

    messages.success(
        request,
        success_message
    )

    return redirect(destination)


# Admin transaction monitoring
@role_required(User.Role.ADMIN)
@require_safe
def transaction_list(request):

    records = BorrowRequest.objects.select_related(
        "item",
        "item__owner",
        "item__category",
        "borrower"
    ).all()

    status = request.GET.get("status", "")

    valid_statuses = [
        choice[0]
        for choice in BorrowRequest.Status.choices
    ]

    if status in valid_statuses:
        records = records.filter(status=status)

    context = {
        "records": records,
        "statuses": BorrowRequest.Status.choices,
        "selected_status": status,
    }

    return render(
        request,
        "borrowing/transactions.html",
        context
    )