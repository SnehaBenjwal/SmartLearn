from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def is_teacher(user):
    """Teachers (and superusers) can create courses and quizzes."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return hasattr(user, "profile") and user.profile.role == "teacher"


def teacher_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        if not is_teacher(request.user):
            messages.error(request, "Only teachers can do that.")
            return redirect("home")
        return view(request, *args, **kwargs)

    return wrapper
