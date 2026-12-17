import mimetypes
import os
import re

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, HttpResponseNotAllowed
from django.shortcuts import render
from django.utils._os import safe_join

from lessons.models import Lesson


def home(request):
    lessons = Lesson.objects.filter(is_published=True).order_by('-created_at')
    return render(request, 'home.html', {'lessons': lessons})


def serve_media(request, path):
    """Serve local development media with HTTP byte-range support for audio seeking."""
    if not settings.DEBUG:
        raise Http404

    if request.method not in ('GET', 'HEAD'):
        return HttpResponseNotAllowed(['GET', 'HEAD'])

    try:
        file_path = safe_join(str(settings.MEDIA_ROOT), path)
    except ValueError:
        raise Http404

    if not os.path.isfile(file_path):
        raise Http404

    file_size = os.path.getsize(file_path)
    content_type = mimetypes.guess_type(file_path)[0] or 'application/octet-stream'
    range_header = request.headers.get('Range')
    byte_range = re.fullmatch(r'bytes=(\d*)-(\d*)', range_header or '')

    if range_header and not byte_range:
        response = HttpResponse(status=416)
        response['Content-Range'] = f'bytes */{file_size}'
        response['Accept-Ranges'] = 'bytes'
        return response

    start, end = 0, max(file_size - 1, 0)
    status_code = 200

    if byte_range:
        first, last = byte_range.groups()
        if not first and not last:
            response = HttpResponse(status=416)
            response['Content-Range'] = f'bytes */{file_size}'
            response['Accept-Ranges'] = 'bytes'
            return response

        if first:
            start = int(first)
            end = int(last) if last else end
        else:
            suffix_length = int(last)
            start = max(file_size - suffix_length, 0)

        if start >= file_size or end < start or file_size == 0:
            response = HttpResponse(status=416)
            response['Content-Range'] = f'bytes */{file_size}'
            response['Accept-Ranges'] = 'bytes'
            return response

        end = min(end, file_size - 1)
        status_code = 206

    content_length = end - start + 1 if file_size else 0

    if request.method == 'HEAD':
        response = HttpResponse(status=status_code, content_type=content_type)
    else:
        audio_file = open(file_path, 'rb')
        audio_file.seek(start)
        response = FileResponse(audio_file, content_type=content_type)

    response.status_code = status_code
    response['Accept-Ranges'] = 'bytes'
    response['Content-Length'] = str(content_length)
    response['Content-Disposition'] = 'inline'
    if status_code == 206:
        response['Content-Range'] = f'bytes {start}-{end}/{file_size}'
    return response
