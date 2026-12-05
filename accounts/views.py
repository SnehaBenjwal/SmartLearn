from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from courses.models import Course, Enrollment, LessonNote
from quizzes.models import Attempt

from .forms import ProfileUpdateForm, RegisterForm
from .models import Profile
from .utils import is_teacher


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to SmartLearn!")
        return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    prof, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileUpdateForm(request.POST or None, instance=prof, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")

    enrollments = Enrollment.objects.filter(student=request.user).select_related("course")
    certificates = [
        e for e in enrollments if e.course.lessons.count() > 0 and e.progress_percent == 100
    ]
    notes_count = LessonNote.objects.filter(student=request.user).exclude(content="").count()
    attempts_count = Attempt.objects.filter(student=request.user).count()
    taught_courses = Course.objects.filter(teacher=request.user) if is_teacher(request.user) else Course.objects.none()

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": prof,
            "certificates": certificates,
            "enrollments_count": enrollments.count(),
            "notes_count": notes_count,
            "attempts_count": attempts_count,
            "taught_courses": taught_courses,
        },
    )
