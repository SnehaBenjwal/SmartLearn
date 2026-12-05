from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/new/", views.course_create, name="course_create"),
    path("courses/<int:pk>/", views.course_detail, name="course_detail"),
    path("courses/<int:pk>/edit/", views.course_edit, name="course_edit"),
    path("courses/<int:pk>/delete/", views.course_delete, name="course_delete"),
    path("courses/<int:pk>/enroll/", views.enroll, name="enroll"),
    path("courses/<int:pk>/unenroll/", views.unenroll, name="unenroll"),
    path("courses/<int:pk>/review/", views.review_add, name="review_add"),
    path("courses/<int:pk>/certificate/", views.course_certificate, name="course_certificate"),
    path("courses/<int:course_pk>/lessons/new/", views.lesson_create, name="lesson_create"),
    path("courses/<int:pk>/doubts/add/", views.doubt_add, name="doubt_add"),
    path("doubts/<int:doubt_pk>/reply/", views.reply_add, name="reply_add"),
    path("lessons/<int:pk>/", views.lesson_detail, name="lesson_detail"),
    path("lessons/<int:pk>/edit/", views.lesson_edit, name="lesson_edit"),
    path("lessons/<int:pk>/delete/", views.lesson_delete, name="lesson_delete"),
    path("lessons/<int:pk>/complete/", views.lesson_complete, name="lesson_complete"),
    path("lessons/<int:pk>/note/", views.lesson_note_save, name="lesson_note_save"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/<int:pk>/toggle/", views.wishlist_toggle, name="wishlist_toggle"),
]
