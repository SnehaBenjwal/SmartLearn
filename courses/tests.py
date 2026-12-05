import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from quizzes.models import Attempt, Question, Quiz

from .models import ContactMessage, Course, Enrollment, Lesson, LessonNote, Review, WishlistItem


class SmartLearnIntegrationTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("teach", password="pass1234", email="t@example.com")
        Profile.objects.create(user=self.teacher, role="teacher")
        self.student = User.objects.create_user("stud", password="pass1234", email="s@example.com")
        Profile.objects.create(user=self.student, role="student")

        self.course = Course.objects.create(
            title="Python Mastery",
            description="Learn Python deeply.",
            category="Programming",
            level="Intermediate",
            duration_hours=5,
            teacher=self.teacher,
        )
        self.lesson1 = Lesson.objects.create(
            course=self.course, title="Intro", content="Welcome to Python.", order=1, duration_minutes=12
        )
        self.lesson2 = Lesson.objects.create(
            course=self.course, title="Functions", content="Def keyword.", order=2, duration_minutes=15
        )
        self.quiz = Quiz.objects.create(course=self.course, title="Python Quiz")
        self.q1 = Question.objects.create(
            quiz=self.quiz,
            text="Keyword for function?",
            option_a="fn",
            option_b="def",
            option_c="fun",
            option_d="make",
            correct_answer="B",
        )

    def test_public_pages_and_filters(self):
        for url in [reverse("home"), reverse("course_list"), reverse("about"), reverse("contact"), reverse("wishlist")]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)

        resp = self.client.get(reverse("course_list"), {"q": "Python", "level": "Intermediate", "sort": "rating"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Python Mastery")

        resp_empty = self.client.get(reverse("course_list"), {"level": "Advanced"})
        self.assertNotContains(resp_empty, "Python Mastery")

    def test_contact_json_post(self):
        resp = self.client.post(
            reverse("contact"),
            data=json.dumps({
                "name": "Asha",
                "email": "asha@example.com",
                "subject": "Question",
                "message": "Hello, I love SmartLearn!",
            }),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_student_learning_notes_reviews_wishlist_and_certificate(self):
        self.client.force_login(self.student)

        # Wishlist toggle
        wresp = self.client.post(reverse("wishlist_toggle", args=[self.course.pk]))
        self.assertEqual(wresp.status_code, 200)
        self.assertTrue(wresp.json()["saved"])
        self.assertTrue(WishlistItem.objects.filter(user=self.student, course=self.course).exists())

        # Certificate locked before completion
        self.client.post(reverse("enroll", args=[self.course.pk]))
        cert_locked = self.client.get(reverse("course_certificate", args=[self.course.pk]))
        self.assertEqual(cert_locked.status_code, 302)

        # Lesson detail & DB note save
        ld = self.client.get(reverse("lesson_detail", args=[self.lesson1.pk]))
        self.assertEqual(ld.status_code, 200)
        nresp = self.client.post(
            reverse("lesson_note_save", args=[self.lesson1.pk]),
            data=json.dumps({"content": "Remember indentation!"}),
            content_type="application/json",
        )
        self.assertEqual(nresp.status_code, 200)
        self.assertEqual(LessonNote.objects.get(student=self.student, lesson=self.lesson1).content, "Remember indentation!")

        # Complete both lessons -> unlock certificate
        self.client.post(reverse("lesson_complete", args=[self.lesson1.pk]))
        self.client.post(reverse("lesson_complete", args=[self.lesson2.pk]))
        cert_ok = self.client.get(reverse("course_certificate", args=[self.course.pk]))
        self.assertEqual(cert_ok.status_code, 200)
        self.assertContains(cert_ok, "Python Mastery")

        # Review
        self.client.post(reverse("review_add", args=[self.course.pk]), {"rating": 5, "comment": "Awesome course!"})
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(self.course.average_rating, 5.0)

        # Quiz take & result
        qresp = self.client.post(reverse("quiz_take", args=[self.quiz.pk]), {f"q{self.q1.id}": "B"})
        self.assertEqual(qresp.status_code, 200)
        self.assertContains(qresp, "100%")
        self.assertEqual(Attempt.objects.filter(student=self.student).count(), 1)

        # Dashboard & profile
        dash = self.client.get(reverse("dashboard"))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, "Certificates earned")

        prof = self.client.post(
            reverse("profile"),
            {"first_name": "Stud", "last_name": "One", "email": "s@example.com", "headline": "Learner", "bio": "Hi"},
        )
        self.assertEqual(prof.status_code, 302)
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "Stud")

        # Unenroll
        self.client.post(reverse("unenroll", args=[self.course.pk]))
        self.assertFalse(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_teacher_course_lesson_quiz_management_and_permissions(self):
        # Student cannot access teacher routes
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("course_edit", args=[self.course.pk])).status_code, 302)

        # Teacher can edit course, edit lesson, manage quiz, delete question, and load instructor dashboard
        self.client.force_login(self.teacher)
        tdash = self.client.get(reverse("dashboard"))
        self.assertEqual(tdash.status_code, 200)
        self.assertContains(tdash, "Instructor Dashboard")

        self.client.post(
            reverse("course_edit", args=[self.course.pk]),
            {
                "title": "Python Mastery v2",
                "category": "Programming",
                "level": "Advanced",
                "duration_hours": 6,
                "description": "Updated description",
            },
        )
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Python Mastery v2")

        self.client.post(
            reverse("lesson_edit", args=[self.lesson1.pk]),
            {"title": "Intro Updated", "order": 1, "duration_minutes": 20, "content": "New notes"},
        )
        self.lesson1.refresh_from_db()
        self.assertEqual(self.lesson1.title, "Intro Updated")

        qm = self.client.get(reverse("quiz_manage", args=[self.quiz.pk]))
        self.assertEqual(qm.status_code, 200)
        self.assertContains(qm, "Keyword for function?")

        self.client.post(reverse("question_delete", args=[self.q1.pk]))
        self.assertEqual(self.quiz.questions.count(), 0)
