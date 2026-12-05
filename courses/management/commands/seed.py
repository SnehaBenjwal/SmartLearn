from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Profile
from courses.models import Course, Lesson
from quizzes.models import Question, Quiz


class Command(BaseCommand):
    help = "Adds demo users, courses, lessons and quizzes."

    def handle(self, *args, **options):
        if Course.objects.exists():
            self.stdout.write("Demo data already exists. Nothing to do.")
            return

        teacher = User.objects.create_user("teacher1", password="pass1234")
        Profile.objects.create(user=teacher, role="teacher")
        student = User.objects.create_user("student1", password="pass1234")
        Profile.objects.create(user=student, role="student")

        py = Course.objects.create(
            title="Python for Beginners", category="Programming", teacher=teacher,
            description="Learn Python from scratch: variables, loops, functions and more.",
        )
        Lesson.objects.create(
            course=py, order=1, title="Introduction to Python",
            content="Python is a simple, readable programming language.\nIt is used in web development, data science and automation.",
            video_url="https://www.youtube.com/watch?v=kqtD5dpn9C8",
        )
        Lesson.objects.create(
            course=py, order=2, title="Variables and Data Types",
            content="A variable stores a value.\nCommon types are int, float, str and bool.\n\nExample: name = 'Asha'",
        )
        Lesson.objects.create(
            course=py, order=3, title="Loops and Conditions",
            content="Use if/else to make decisions and for/while to repeat actions.",
        )
        quiz = Quiz.objects.create(course=py, title="Python Basics Quiz")
        Question.objects.create(
            quiz=quiz, text="Which keyword defines a function in Python?",
            option_a="func", option_b="def", option_c="function", option_d="define", correct_answer="B",
        )
        Question.objects.create(
            quiz=quiz, text="Which of these is a string?",
            option_a="42", option_b="3.14", option_c="'hello'", option_d="True", correct_answer="C",
        )
        Question.objects.create(
            quiz=quiz, text="Which loop runs while a condition is true?",
            option_a="for", option_b="repeat", option_c="loop", option_d="while", correct_answer="D",
        )

        web = Course.objects.create(
            title="Web Basics with HTML and CSS", category="Programming", teacher=teacher,
            description="Build your first web page using HTML and style it with CSS.",
        )
        Lesson.objects.create(
            course=web, order=1, title="What is HTML?",
            content="HTML describes the structure of a web page using tags such as <h1> and <p>.",
        )
        Lesson.objects.create(
            course=web, order=2, title="Styling with CSS",
            content="CSS controls colours, fonts and layout of HTML elements.",
        )

        Course.objects.create(
            title="Study Skills and Time Management", category="Personal Growth", teacher=teacher,
            description="Practical techniques to plan your study time and remember more.",
        )

        self.stdout.write(self.style.SUCCESS(
            "Demo data created. Logins: teacher1 / pass1234 and student1 / pass1234"
        ))
