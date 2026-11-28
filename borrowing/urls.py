from django.urls import path
from . import views

app_name = "borrowing"

urlpatterns = [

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