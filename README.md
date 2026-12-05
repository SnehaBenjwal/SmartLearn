# SmartLearn: premium UI + Django backend (integrated)

## Run
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed          # demo users + courses
    python manage.py runserver     # open http://127.0.0.1:8000/

Demo logins (password pass1234): student1, teacher1

## What is connected to the backend
Courses, search, category filter and sorting, enrollment, lessons, progress, quizzes (scored and saved),
dashboard stats and weak topics, doubt forum, teacher tools, login/signup/logout with roles.

## Browser-side only (no database)
Dark mode, wishlist hearts, lesson notes, recent searches.
Course images and avatars are placeholders from picsum.photos / pravatar.cc (need internet).
