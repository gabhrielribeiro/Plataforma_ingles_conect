from django.shortcuts import render

from lessons.models import Lesson


def home(request):
    lessons = Lesson.objects.filter(is_published=True).order_by('-created_at')
    return render(request, 'home.html', {'lessons': lessons})
