from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render


User = get_user_model()


@login_required
def home(request):

    if request.user.role == User.Role.ADMIN:

        context = {
            "total_users": User.objects.count(),

            "total_students": User.objects.filter(
                role=User.Role.MEMBER
            ).count(),

            "total_admins": User.objects.filter(
                role=User.Role.ADMIN
            ).count(),

            "suspended_users": User.objects.filter(
                is_active=False
            ).count(),

            "recent_users": User.objects.order_by(
                "-date_joined"
            )[:5],
        }

        return render(
            request,
            "dashboard/admin.html",
            context
        )

    elif request.user.role == User.Role.MEMBER:

        return render(
            request,
            "dashboard/student.html"
        )

    raise PermissionDenied