from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import is_teacher, teacher_required
from courses.models import Course

from .forms import QuestionForm, QuizForm
from .models import Attempt, Question, Quiz


@login_required
def quiz_take(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=pk)
    questions = list(quiz.questions.all())

    if request.method == "POST":
        score = 0
        wrong_count = 0
        unanswered_count = 0
        review = []
        for q in questions:
            chosen = request.POST.get(f"q{q.id}", "")
            right = chosen == q.correct_answer
            if right:
                score += 1
            elif chosen:
                wrong_count += 1
            else:
                unanswered_count += 1
            opts = dict(q.options())
            review.append(
                {
                    "question": q,
                    "chosen": chosen,
                    "chosen_text": opts.get(chosen, ""),
                    "right": right,
                }
            )
        # Only student attempts are saved (teacher previews are not)
        if not is_teacher(request.user):
            Attempt.objects.create(student=request.user, quiz=quiz, score=score, total=len(review))
        percent = round(score * 100 / len(review)) if review else 0
        return render(
            request,
            "quizzes/quiz_result.html",
            {
                "quiz": quiz,
                "review": review,
                "score": score,
                "wrong_count": wrong_count,
                "unanswered_count": unanswered_count,
                "total": len(review),
                "percent": percent,
            },
        )

    return render(request, "quizzes/quiz_take.html", {"quiz": quiz, "questions": questions})


@teacher_required
def quiz_create(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    if course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only create quizzes in your own courses.")
        return redirect("course_detail", pk=course.pk)
    form = QuizForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        quiz = form.save(commit=False)
        quiz.course = course
        quiz.save()
        messages.success(request, "Quiz created. Add your questions now.")
        return redirect("question_add", quiz_pk=quiz.pk)
    return render(
        request, "courses/form.html", {"form": form, "heading": f"New quiz for {course.title}"}
    )


@teacher_required
def quiz_manage(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=pk)
    if quiz.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only manage quizzes in your own courses.")
        return redirect("course_detail", pk=quiz.course.pk)
    return render(
        request,
        "quizzes/quiz_manage.html",
        {"quiz": quiz, "questions": quiz.questions.all()},
    )


@teacher_required
@require_POST
def quiz_delete(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=pk)
    course_pk = quiz.course.pk
    if quiz.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only delete quizzes in your own courses.")
        return redirect("course_detail", pk=course_pk)
    quiz.delete()
    messages.success(request, "Quiz deleted.")
    return redirect("course_detail", pk=course_pk)


@teacher_required
def question_add(request, quiz_pk):
    quiz = get_object_or_404(Quiz.objects.select_related("course"), pk=quiz_pk)
    if quiz.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "You can only add questions to your own quizzes.")
        return redirect("course_detail", pk=quiz.course.pk)
    form = QuestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        question = form.save(commit=False)
        question.quiz = quiz
        question.save()
        messages.success(request, "Question added.")
        if "add_another" in request.POST:
            return redirect("question_add", quiz_pk=quiz.pk)
        return redirect("quiz_manage", pk=quiz.pk)
    return render(
        request,
        "quizzes/question_form.html",
        {"form": form, "quiz": quiz, "count": quiz.questions.count()},
    )


@teacher_required
@require_POST
def question_delete(request, pk):
    question = get_object_or_404(Question.objects.select_related("quiz__course"), pk=pk)
    quiz_pk = question.quiz.pk
    if question.quiz.course.teacher != request.user and not request.user.is_superuser:
        messages.error(request, "Not allowed.")
        return redirect("course_detail", pk=question.quiz.course.pk)
    question.delete()
    messages.success(request, "Question removed.")
    return redirect("quiz_manage", pk=quiz_pk)
