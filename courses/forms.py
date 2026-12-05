from django import forms

from .models import Course, Lesson, Review


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "category", "level", "duration_hours", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Python for Data Science"}),
            "category": forms.TextInput(attrs={"placeholder": "e.g. Programming, Design, Business"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Describe what students will learn and build..."}),
        }


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "order", "duration_minutes", "content", "video_url", "resource_link"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Working with Lists and Loops"}),
            "content": forms.Textarea(attrs={"rows": 6, "placeholder": "Write clear lesson notes, examples, and key takeaways..."}),
            "video_url": forms.URLInput(attrs={"placeholder": "https://www.youtube.com/watch?v=..."}),
            "resource_link": forms.URLInput(attrs={"placeholder": "https://... (optional PDF or slides)"}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Share your experience with this course..."}),
        }
