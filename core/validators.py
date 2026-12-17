from pathlib import Path

from django.core.exceptions import ValidationError


MAX_AUDIO_FILE_SIZE = 200 * 1024 * 1024  # 200 MB
MAX_IMAGE_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
AUDIO_EXTENSIONS = {'.m4a', '.mp3', '.ogg', '.wav'}
IMAGE_EXTENSIONS = {'.jpeg', '.jpg', '.png', '.webp'}
AUDIO_CONTENT_TYPES = {
    'audio/m4a',
    'audio/mp4',
    'audio/mpeg',
    'audio/ogg',
    'audio/wav',
    'audio/x-m4a',
    'audio/x-wav',
}
IMAGE_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}


def _validate_upload(upload, *, extensions, content_types, max_size, label):
    extension = Path(upload.name).suffix.lower()
    if extension not in extensions:
        allowed = ', '.join(sorted(extensions))
        raise ValidationError(f'{label} deve usar um destes formatos: {allowed}.')

    if upload.size > max_size:
        raise ValidationError(f'{label} excede o tamanho máximo permitido.')

    content_type = getattr(upload, 'content_type', '')
    # Alguns navegadores não informam o MIME; nesses casos a extensão ainda é
    # validada. Quando o MIME existe, ele deve corresponder ao arquivo enviado.
    if content_type and content_type not in content_types:
        raise ValidationError(f'{label} possui um tipo de arquivo inválido.')


def validate_audio_file(upload):
    _validate_upload(
        upload,
        extensions=AUDIO_EXTENSIONS,
        content_types=AUDIO_CONTENT_TYPES,
        max_size=MAX_AUDIO_FILE_SIZE,
        label='Áudio',
    )


def validate_image_file(upload):
    _validate_upload(
        upload,
        extensions=IMAGE_EXTENSIONS,
        content_types=IMAGE_CONTENT_TYPES,
        max_size=MAX_IMAGE_FILE_SIZE,
        label='Imagem',
    )
