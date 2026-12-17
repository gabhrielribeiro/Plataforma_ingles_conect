from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from core.views import serve_media

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('conta/', include('accounts.urls')),
]

if settings.DEBUG:
    media_prefix = settings.MEDIA_URL.lstrip('/')
    urlpatterns.insert(0, path(f'{media_prefix}<path:path>', serve_media, name='media_file'))
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
