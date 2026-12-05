import json
import math

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import Profile
from accounts.utils import is_teacher, teacher_required
from quizzes.models import Attempt, Quiz

from .forms import CourseForm, LessonForm, ReviewForm
from .models import ContactMessage, Course, Doubt, Enrollment, Lesson, LessonNote, Reply, Review, WishlistItem


def _enrolled_ids(user):
    if not user.is_authenticated:
        return set()
    return set(Enrollment.objects.filter(student=user).values_list("course_id", flat=True))


def home(request):
    courses = (
        Course.objects.annotate(n=Count("enrollments", distinct=True), avg_r=Avg("reviews__rating"))
        .select_related("teacher")
        .order_by("-n", "-created_on")[:8]
    )
    categories = Course.objects.values("category").annotate(n=Count("id")).order_by("-n")[:8]
    stats = {
        "learners": Profile.objects.filter(role="student").count(),
        "courses": Course.objects.count(),
        "teachers": Profile.objects.filter(role="teacher").count(),
        "lessons": Lesson.objects.count(),
    }
    return render(
        request,
        "courses/home.html",
        {
            "courses": courses,
            "categories": categories,
            "stats": stats,
            "enrolled_ids": _enrolled_ids(request.user),
        },
    )


def about(request):
    stats = {
        "learners": Profile.objects.filter(role="student").count(),
        "courses": Course.objects.count(),
        "teachers": Profile.objects.filter(role="teacher").count(),
        "lessons": Lesson.objects.count(),
    }
    return render(request, "courses/about.html", {"stats": stats})


def contact(request):
    if request.method == "POST":
        if request.content_type == "application/json":
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)
        else:
            data = request.POST

        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip()
        subject = (data.get("subject") or "").strip()
        message_text = (data.get("message") or "").strip()

        if len(name) < 2 or "@" not in email or not subject or len(message_text) < 10:
            if request.content_type == "application/json":
                return JsonResponse({"ok": False, "error": "Please fill all fields properly."}, status=400)
            messages.error(request, "Please fill all contact fields accurately.")
            return redirect("contact")

        ContactMessage.objects.create(name=name, email=email, subject=subject, message=message_text)
        if request.content_type == "application/json":
            return JsonResponse({"ok": True})
        messages.success(request, "Message sent! We'll get back to you soon.")
        return redirect("contact")

    return render(request, "courses/contact.html")


def wishlist(request):
    """For logged-in users, uses DB WishlistItem; guests also get localStorage filtering."""
    courses = Course.objects.annotate(
        n=Count("enrollments", distinct=True), avg_r=Avg("reviews__rating")
    ).select_related("teacher")
    return render(
        request,
        "courses/wishlist.html",
        {
            "courses": courses,
            "enrolled_ids": _enrolled_ids(request.user),
        },
    )


@require_POST
def wishlist_toggle(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "course_id": course.pk})
    item = WishlistItem.objects.filter(user=request.user, course=course).first()
    if item:
        item.delete()
        saved = False
    else:
        WishlistItem.objects.create(user=request.user, course=course)
        saved = True
    count = WishlistItem.objects.filter(user=request.user).count()
    return JsonResponse({"authenticated": True, "saved": saved, "count": count, "course_id": course.pk})


def course_list(request):
    """Search by keyword and filter by category, level, and sort order."""
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    level = request.GET.get("level", "").strip()
    sort = request.GET.get("sort", "new")
    courses = Course.objects.annotate(
        n=Count("enrollments", distinct=True), avg_r=Avg("reviews__rating")
    ).select_related("teacher")
    if query:
        courses = courses.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(category__icontains=query)
        )
    if category:
        courses = courses.filter(category=category)
    if level:
        courses = courses.filter(level=level)

    if sort == "popular":
        courses = courses.order_by("-n", "-created_on")
    elif sort == "rating":
        courses = courses.order_by("-avg_r", "-n", "-created_on")
    else:
        courses = courses.order_by("-created_on")

    categories = Course.objects.values_list("category", flat=True).distinct().order_by("category")
    levels = [c[0] for c in Course.LEVEL_CHOICES]
    return render(
        request,
        "courses/course_list.html",
        {
            "courses": courses,
            "categories": categories,
            "levels": levels,
            "query": query,
            "selected": category,
            "selected_level": level,
            "sort": sort,
            "enrolled_ids": _enrolled_ids(request.user),
        },
    )


def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("teacher"), pk=pk)
    enrollment = None
    user_review = None
    best_scores = {}
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        user_review = Review.objects.filter(student=request.user, course=course).first()
        for a in Attempt.objects.filter(student=request.user, quiz__course=course):
            if a.quiz_id not in best_scores or a.percent > best_scores[a.quiz_id]:
                best_scores[a.quiz_id] = a.percent

    lessons = list(course.lessons.all())
    quizzes = list(course.quizzes.prefetch_related("questions"))
    reviews = list(course.reviews.select_related("student"))
    done_ids = list(enrollment.completed_lessons.values_list("id", flat=True)) if enrollment else []
    is_completed = bool(enrollment and lessons and len(done_ids) >= len(lessons))
    review_form = ReviewForm(instance=user_review)

    context = {
        "course": course,
        "lessons": lessons,
        "quizzes": quizzes,
        "doubts": course.doubts.select_related("student").prefetch_related("replies__user"),
        "reviews": reviews,
        "review_form": review_form,
        "user_review": user_review,
        "enrollment": enrollment,
        "is_completed": is_completed,
        "is_owner": course.teacher == request.user or request.user.is_superuser,
        "related": Course.objects.filter(category=course.category)
        .exclude(pk=pk)
        .annotate(n=Count("enrollments", distinct=True))[:3],
        "done_ids": done_ids,
        "best_scores": best_scores,
        "enrolled_ids": _enrolled_ids(request.user),
    }
    return render(request, "courses/course_detail.html", context)


@login_required
@require_POST
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if is_teacher(request.user):
        messages.error(request, "Teachers cannot enroll in courses.")
    else:
        Enrollment.objects.get_or_create(student=request.user, course=course)
        messages.success(request, f"You are enrolled in {course.title}.")
    return redirect("course_detail", pk=pk)


@login_required
@require_POST
def unenroll(request, pk):
    course = get_object_or_404(Course, pk=pk)
    deleted, _ = Enrollment.objects.filter(student=request.user, course=course).delete()
    if deleted:
        messages.success(request, f"You have unenrolled from {course.title}.")
    return redirect("course_detail", pk=pk)


@login_required
@require_POST
def review_add(request, pk):
    course = get_object_or_404(Course, pk=pk)
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if not enrollment:
        messages.error(request, "Enroll in the course to leave a review.")
        return redirect("course_detail", pk=pk)
    existing = Review.objects.filter(student=request.user, course=course).first()
    form = ReviewForm(request.POST, instance=existing)
    if form.is_valid():
        rev = form.save(commit=False)
        rev.student = request.user
        rev.course = course
        rev.save()
        messages.success(request, "Thank you! Your review has been saved.")
    else:
        messages.error(request, "Please select a valid star rating (1–5).")
    return redirect("course_detail", pk=pk)


@login_required
def course_certificate(request, pk):
    course = get_object_or_404(Course.objects.select_related("teacher"), pk=pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    if course.lessons.count() == 0 or enrollment.progress_percent < 100:
        messages.error(request, "Complete all lessons in this course to unlock your certificate.")
        return redirect("course_detail", pk=pk)
    cert_code = f"SL-{course.pk:03d}-{request.user.pk:04d}-{enrollment.enrolled_on.strftime('%Y%m')}"
    return render(
        request,
        "courses/certificate.html",
        {
            "course": course,
            "enrollment": enrollment,
            "cert_code": cert_code,
            "issued_on": timezone.now(),
        },
    )


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("course__teacher"), pk=pk)
    course = lesson.course
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if not enrollment and course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "Please enroll in the course to open its lessons.")
        return redirect("course_detail", pk=course.pk)
    all_lessons = list(course.lessons.all())
    idx = all_lessons.index(lesson)
    note_obj = LessonNote.objects.filter(student=request.user, lesson=lesson).first()
    word_count = len((lesson.content or "").split())
    read_minutes = max(1, math.ceil(word_count / 180))
    context = {
        "prev_lesson": all_lessons[idx - 1] if idx > 0 else None,
        "next_lesson": all_lessons[idx + 1] if idx < len(all_lessons) - 1 else None,
        "lesson": lesson,
        "course": course,
        "lessons": all_lessons,
        "quizzes": course.quizzes.all(),
        "enrollment": enrollment,
        "done_ids": list(enrollment.completed_lessons.values_list("id", flat=True)) if enrollment else [],
        "note_content": note_obj.content if note_obj else "",
        "read_minutes": read_minutes,
        "is_owner": course.teacher == request.user or request.user.is_superuser,
    }
    return render(request, "courses/lesson_detail.html", context)


@login_required
@require_POST
def lesson_complete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=lesson.course)
    if request.POST.get("action") == "unmark":
        enrollment.completed_lessons.remove(lesson)
        messages.success(request, "Lesson marked as incomplete.")
        return redirect("lesson_detail", pk=lesson.pk)

    enrollment.completed_lessons.add(lesson)
    nxt = enrollment.next_lesson
    if nxt:
        messages.success(request, "Lesson completed. Moving to the next lesson!")
        return redirect("lesson_detail", pk=nxt.pk)
    messages.success(request, "Congratulations! You completed every lesson in this course!")
    return redirect("course_detail", pk=lesson.course.pk)


@login_required
@require_POST
def lesson_note_save(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    enrollment = Enrollment.objects.filter(student=request.user, course=lesson.course).first()
    if not enrollment and lesson.course.teacher != request.user and not request.user.is_superuser:
        return JsonResponse({"ok": False, "error": "Not allowed"}, status=403)
    try:
        payload = json.loads(request.body)
        content = payload.get("content", "")
    except json.JSONDecodeError:
        content = request.POST.get("content", "")
    note, _ = LessonNote.objects.update_or_create(
        student=request.user, lesson=lesson, defaults={"content": content}
    )
    return JsonResponse({"ok": True, "updated_on": note.updated_on.strftime("%H:%M")})


@login_required
def dashboard(request):
    if is_teacher(request.user):
        courses = (
            Course.objects.filter(teacher=request.user)
            .annotate(
                lesson_count=Count("lessons", distinct=True),
                quiz_count=Count("quizzes", distinct=True),
                student_count=Count("enrollments", distinct=True),
                avg_r=Avg("reviews__rating"),
            )
            .order_by("-created_on")
        )
        total_students = sum(c.student_count for c in courses)
        total_lessons = sum(c.lesson_count for c in courses)
        total_quizzes = sum(c.quiz_count for c in courses)
        recent_doubts = (
            Doubt.objects.filter(course__teacher=request.user)
            .select_related("course", "student")
            .prefetch_related("replies")
            .order_by("-created_on")[:8]
        )
        unanswered_count = Doubt.objects.filter(course__teacher=request.user, replies__isnull=True).count()
        return render(
            request,
            "courses/dashboard_teacher.html",
            {
                "courses": courses,
                "total_students": total_students,
                "total_lessons": total_lessons,
                "total_quizzes": total_quizzes,
                "recent_doubts": recent_doubts,
                "unanswered_count": unanswered_count,
            },
        )

    enrollments = (
        Enrollment.objects.filter(student=request.user)
        .select_related("course", "course__teacher")
        .prefetch_related("course__lessons", "completed_lessons")
    )
    attempts = Attempt.objects.filter(student=request.user).select_related("quiz__course")

    best = {}
    for a in attempts:
        if a.quiz_id not in best or a.percent > best[a.quiz_id].percent:
            best[a.quiz_id] = a
    weak = [a for a in best.values() if a.percent < 60]

    my_categories = [e.course.category for e in enrollments]
    enrolled_ids = [e.course_id for e in enrollments]
    recommended = (
        Course.objects.filter(category__in=my_categories)
        .exclude(id__in=enrolled_ids)
        .annotate(n=Count("enrollments", distinct=True))[:4]
    )
    if not recommended and enrolled_ids:
        recommended = Course.objects.exclude(id__in=enrolled_ids).annotate(n=Count("enrollments", distinct=True))[:4]

    chart_attempts = list(attempts.order_by("taken_on"))[-10:]
    chart_items = [
        {
            "label": f"{a.quiz.title[:16]}",
            "full_title": a.quiz.title,
            "date": a.taken_on.strftime("%d %b"),
            "score": a.percent,
            "raw": f"{a.score}/{a.total}",
        }
        for a in chart_attempts
    ]

    lessons_done = sum(e.completed_lessons.count() for e in enrollments)
    avg_score = round(sum(a.percent for a in best.values()) / len(best)) if best else None
    certificates = [
        e for e in enrollments if e.course.lessons.count() > 0 and e.progress_percent == 100
    ]
    notes_count = LessonNote.objects.filter(student=request.user).exclude(content="").count()
    xp = lessons_done * 25 + attempts.count() * 15 + len(certificates) * 100
    if xp >= 500:
        rank = "Master Scholar"
    elif xp >= 200:
        rank = "Rising Star"
    elif xp >= 50:
        rank = "Active Learner"
    else:
        rank = "Explorer"

    context = {
        "attempt_count": attempts.count(),
        "lessons_done": lessons_done,
        "avg_score": avg_score,
        "enrollments": enrollments,
        "certificates": certificates,
        "notes_count": notes_count,
        "xp": xp,
        "rank": rank,
        "attempts": attempts[:6],
        "weak": weak,
        "recommended": recommended,
        "chart_items": chart_items,
        "has_attempts": bool(chart_attempts),
    }
    return render(request, "courses/dashboard_student.html", context)


@teacher_required
def course_create(request):
    form = CourseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        course = form.save(commit=False)
        course.teacher = request.user
        course.save()
        messages.success(request, "Course created. Now add some lessons.")
        return redirect("course_detail", pk=course.pk)
    return render(request, "courses/form.html", {"form": form, "heading": "Create a new course"})


@teacher_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only edit your own courses.")
        return redirect("course_detail", pk=course.pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Course updated.")
        return redirect("course_detail", pk=course.pk)
    return render(request, "courses/form.html", {"form": form, "heading": f"Edit “{course.title}”"})


@teacher_required
@require_POST
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only delete your own courses.")
        return redirect("course_detail", pk=course.pk)
    title = course.title
    course.delete()
    messages.success(request, f"Course “{title}” deleted.")
    return redirect("dashboard")


@teacher_required
def lesson_create(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    if course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only add lessons to your own courses.")
        return redirect("course_detail", pk=course.pk)
    next_order = course.lessons.count() + 1
    form = LessonForm(request.POST or None, initial={"order": next_order})
    if request.method == "POST" and form.is_valid():
        lesson = form.save(commit=False)
        lesson.course = course
        lesson.save()
        messages.success(request, "Lesson added.")
        return redirect("course_detail", pk=course.pk)
    return render(
        request, "courses/form.html", {"form": form, "heading": f"Add a lesson to {course.title}"}
    )


@teacher_required
def lesson_edit(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if lesson.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only edit lessons in your own courses.")
        return redirect("course_detail", pk=lesson.course.pk)
    form = LessonForm(request.POST or None, instance=lesson)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Lesson updated.")
        return redirect("lesson_detail", pk=lesson.pk)
    return render(request, "courses/form.html", {"form": form, "heading": f"Edit lesson: {lesson.title}"})


@teacher_required
@require_POST
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    course_pk = lesson.course.pk
    if lesson.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only delete lessons in your own courses.")
        return redirect("course_detail", pk=course_pk)
    lesson.delete()
    messages.success(request, "Lesson deleted.")
    return redirect("course_detail", pk=course_pk)


@login_required
@require_POST
def doubt_add(request, pk):
    course = get_object_or_404(Course, pk=pk)
    text = request.POST.get("text", "").strip()
    if text:
        Doubt.objects.create(course=course, student=request.user, text=text)
        messages.success(request, "Your question was posted.")
    return redirect("course_detail", pk=pk)


@login_required
@require_POST
def reply_add(request, doubt_pk):
    doubt = get_object_or_404(Doubt, pk=doubt_pk)
    text = request.POST.get("text", "").strip()
    if text:
        Reply.objects.create(doubt=doubt, user=request.user, text=text)
        messages.success(request, "Reply posted.")
    return redirect("course_detail", pk=doubt.course.pk)
