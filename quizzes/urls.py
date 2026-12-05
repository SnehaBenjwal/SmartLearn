from django.urls import path

from . import views

urlpatterns = [
    path("<int:pk>/take/", views.quiz_take, name="quiz_take"),
    path("<int:pk>/manage/", views.quiz_manage, name="quiz_manage"),
    path("<int:pk>/delete/", views.quiz_delete, name="quiz_delete"),
    path("new/<int:course_pk>/", views.quiz_create, name="quiz_create"),
    path("<int:quiz_pk>/questions/add/", views.question_add, name="question_add"),
    path("questions/<int:pk>/delete/", views.question_delete, name="question_delete"),
]
