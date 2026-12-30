from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def dashboard(request):
    return render(
        request,
        "accounts/dashboard.html",
        {
            "user": request.user,
            "role_display": request.user.get_role_display(),
        },
    )