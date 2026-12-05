from django.contrib import admin

from .models import ContactMessage, Course, Doubt, Enrollment, Lesson, LessonNote, Reply, Review, WishlistItem

admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Enrollment)
admin.site.register(Doubt)
admin.site.register(Reply)
admin.site.register(Review)
admin.site.register(LessonNote)
admin.site.register(WishlistItem)
admin.site.register(ContactMessage)
