from django.contrib.auth.models import User
from django.db import models

from courses.models import Course


class Quiz(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="quizzes")
    title = models.CharField(max_length=200)

    class Meta:
        verbose_name_plural = "quizzes"

    def __str__(self):
        return f"{self.title} ({self.course.title})"


class Question(models.Model):
    ANSWER_CHOICES = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.CharField(max_length=300)
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=ANSWER_CHOICES)

    def __str__(self):
        return self.text

    def options(self):
        return [("A", self.option_a), ("B", self.option_b), ("C", self.option_c), ("D", self.option_d)]

    def correct_text(self):
        return dict(self.options())[self.correct_answer]


class Attempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    taken_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-taken_on"]

    @property
    def percent(self):
        return round(self.score * 100 / self.total) if self.total else 0

    def __str__(self):
        return f"{self.student.username}: {self.score}/{self.total} in {self.quiz.title}"
