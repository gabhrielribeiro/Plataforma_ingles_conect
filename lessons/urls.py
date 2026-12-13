from django.urls import path

from .views import lesson_detail

urlpatterns = [
    path('<int:pk>/', lesson_detail, name='lesson_detail'),
]
