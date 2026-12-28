from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.urls import include, path

from core.views import serve_media


def serve_service_worker(request):
    service_worker_path = settings.BASE_DIR / "static" / "service-worker.js"
    response = HttpResponse(
        service_worker_path.read_text(encoding="utf-8"),
        content_type="application/javascript; charset=utf-8",
    )
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    response["X-Content-Type-Options"] = "nosniff"
    return response


urlpatterns = [
    path("service-worker.js", serve_service_worker, name="service_worker"),
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("conta/", include("accounts.urls")),
]

if settings.DEBUG:
    media_prefix = settings.MEDIA_URL.lstrip("/")
    urlpatterns.insert(1, path(f"{media_prefix}<path:path>", serve_media, name="media_file"))
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
