from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    LEVEL_CHOICES = [
        ("Beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="Beginner")
    duration_hours = models.PositiveIntegerField(default=2, help_text="Estimated hours to complete")
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses_taught")
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_on"]

    def __str__(self):
        return self.title

    @property
    def average_rating(self):
        agg = self.reviews.aggregate(avg=models.Avg("rating"))["avg"]
        return round(agg, 1) if agg is not None else None

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def total_minutes(self):
        total = self.lessons.aggregate(s=models.Sum("duration_minutes"))["s"]
        return total or (self.duration_hours * 60)


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="Lesson notes / explanation")
    video_url = models.URLField(blank=True, help_text="YouTube link (optional)")
    resource_link = models.URLField(blank=True, help_text="Link to PDF or notes (optional)")
    duration_minutes = models.PositiveIntegerField(default=10, help_text="Estimated minutes")
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    @property
    def embed_url(self):
        """Turns a normal YouTube link into an embeddable one."""
        url = self.video_url
        if "watch?v=" in url:
            return url.replace("watch?v=", "embed/").split("&")[0]
        if "youtu.be/" in url:
            return url.replace("youtu.be/", "www.youtube.com/embed/").split("?")[0]
        return url


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_on = models.DateTimeField(auto_now_add=True)
    completed_lessons = models.ManyToManyField(Lesson, blank=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} -> {self.course.title}"

    @property
    def progress_percent(self):
        total = self.course.lessons.count()
        if total == 0:
            return 0
        return round(self.completed_lessons.count() * 100 / total)

    @property
    def next_lesson(self):
        """First lesson not yet completed ('continue where you left off')."""
        done_ids = self.completed_lessons.values_list("id", flat=True)
        return self.course.lessons.exclude(id__in=done_ids).first()


class Doubt(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="doubts")
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_on"]

    def __str__(self):
        return self.text[:50]


class Reply(models.Model):
    doubt = models.ForeignKey(Doubt, on_delete=models.CASCADE, related_name="replies")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_on"]

    def __str__(self):
        return self.text[:50]


class Review(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="reviews")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="course_reviews")
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("course", "student")
        ordering = ["-created_on"]

    def __str__(self):
        return f"{self.course.title} ({self.rating}★ by {self.student.username})"


class LessonNote(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="lesson_notes")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="notes")
    content = models.TextField(blank=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "lesson")
        ordering = ["-updated_on"]

    def __str__(self):
        return f"Note by {self.student.username} on {self.lesson.title}"


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wishlist_items")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="wishlisted_by")
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "course")
        ordering = ["-added_on"]

    def __str__(self):
        return f"{self.user.username} ♥ {self.course.title}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_on"]

    def __str__(self):
        return f"{self.subject} ({self.name})"
