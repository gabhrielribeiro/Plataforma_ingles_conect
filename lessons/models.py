from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import models

from core.storage import get_media_storage
from core.validators import validate_audio_file, validate_image_file


def _upload_path(category, filename):
    extension = Path(filename).suffix.lower()
    return f'lessons/{category}/{uuid4().hex}{extension}'


def cover_upload_path(instance, filename):
    return _upload_path('covers', filename)


def lesson_audio_upload_path(instance, filename):
    return _upload_path('audio', filename)


def vocabulary_audio_upload_path(instance, filename):
    return _upload_path('vocabulary', filename)


def dialogue_audio_upload_path(instance, filename):
    return _upload_path('dialogue', filename)


class Lesson(models.Model):
    title = models.CharField('título', max_length=200)
    description = models.TextField('descrição')
    cover_image = models.FileField(
        'imagem de capa',
        upload_to=cover_upload_path,
        storage=get_media_storage,
        validators=[validate_image_file],
        blank=True,
    )
    main_audio = models.FileField(
        'áudio principal',
        upload_to=lesson_audio_upload_path,
        storage=get_media_storage,
        validators=[validate_audio_file],
        blank=True,
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='lessons',
        verbose_name='professora responsável',
    )
    is_published = models.BooleanField('publicada', default=False)
    created_at = models.DateTimeField('criada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    class Meta:
        verbose_name = 'aula'
        verbose_name_plural = 'aulas'
        ordering = ('-created_at', 'title')

    def __str__(self):
        return self.title


class LessonSection(models.Model):
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='sections',
        verbose_name='aula',
    )
    title = models.CharField('título da seção', max_length=200, default='Vocabulário e conversação')
    order = models.PositiveIntegerField('ordem', default=1)

    class Meta:
        verbose_name = 'seção da aula'
        verbose_name_plural = 'seções da aula'
        ordering = ('order', 'id')

    def __str__(self):
        return f'{self.lesson.title} — {self.title}'


class VocabularyItem(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='vocabulary_items', verbose_name='aula')
    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name='vocabulary_items',
        verbose_name='seção',
        null=True,
        blank=True,
    )
    english = models.CharField('palavra em inglês', max_length=160)
    portuguese = models.CharField('tradução em português', max_length=160)
    audio = models.FileField(
        'áudio de pronúncia',
        upload_to=vocabulary_audio_upload_path,
        storage=get_media_storage,
        validators=[validate_audio_file],
        blank=True,
    )
    order = models.PositiveIntegerField('ordem', default=0)

    class Meta:
        verbose_name = 'item de vocabulário'
        verbose_name_plural = 'itens de vocabulário'
        ordering = ('order', 'id')

    def __str__(self):
        return self.english


class Conversation(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='conversations', verbose_name='aula')
    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name='conversations',
        verbose_name='seção',
        null=True,
        blank=True,
    )
    title = models.CharField('título', max_length=200, default='Conversação')
    order = models.PositiveIntegerField('ordem', default=0)

    class Meta:
        verbose_name = 'conversação'
        verbose_name_plural = 'conversações'
        ordering = ('order', 'id')

    def __str__(self):
        return f'{self.lesson}: {self.title}'


class DialogueLine(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='lines', verbose_name='conversação')
    character = models.CharField('personagem', max_length=100)
    english_text = models.TextField('texto em inglês')
    portuguese_translation = models.TextField('tradução em português')
    audio = models.FileField(
        'áudio da frase',
        upload_to=dialogue_audio_upload_path,
        storage=get_media_storage,
        validators=[validate_audio_file],
        blank=True,
    )
    order = models.PositiveIntegerField('ordem', default=0)

    class Meta:
        verbose_name = 'frase do diálogo'
        verbose_name_plural = 'frases do diálogo'
        ordering = ('order', 'id')

    def __str__(self):
        return f'{self.character}: {self.english_text[:50]}'
