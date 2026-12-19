from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Lesson


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(
        Lesson.objects.filter(is_published=True).prefetch_related(
            'sections__vocabulary_items',
            'sections__conversations__lines',
        ),
        pk=pk,
    )
    return render(request, 'lessons/detail.html', {'lesson': lesson})
