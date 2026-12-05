from django.urls import path
from . import views
from . import messaging_views

app_name = "borrowing"

urlpatterns = [
    path("messages/", messaging_views.inbox, name="messages"),
    path("messages/<int:pk>/", messaging_views.conversation, name="conversation"),
    path("messages/<int:pk>/refresh/", messaging_views.refresh, name="message_refresh"),
    path("messages/<int:pk>/read/", messaging_views.mark_read, name="message_read"),

    path(
        "request/<int:pk>/",
        views.request_item,
        name="request"
    ),

    path(
        "my-requests/",
        views.my_requests,
        name="my_requests"
    ),

    path(
        "incoming/",
        views.incoming_requests,
        name="incoming"
    ),

    path(
        "<int:pk>/<str:action>/",
        views.update_request,
        name="update"
    ),

    path(
    "transactions/",
    views.transaction_list,
    name="transactions"
),

]
