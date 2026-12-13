from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.roles import SISTERS_GROUP
from core.validators import validate_audio_file, validate_image_file

from .models import Conversation, Lesson


User = get_user_model()


class UploadValidationTests(TestCase):
    def test_audio_rejects_an_invalid_extension(self):
        invalid_file = SimpleUploadedFile('nota.txt', b'not an audio file', content_type='text/plain')

        with self.assertRaises(ValidationError):
            validate_audio_file(invalid_file)

    def test_image_rejects_an_audio_content_type(self):
        invalid_file = SimpleUploadedFile('capa.jpg', b'not an image', content_type='audio/mpeg')

        with self.assertRaises(ValidationError):
            validate_image_file(invalid_file)


class LessonAdminOwnershipTests(TestCase):
    def setUp(self):
        sisters = Group.objects.get(name=SISTERS_GROUP)
        self.owner = User.objects.create_user('sister.ana', password='Uma-senha-segura-123')
        self.other_sister = User.objects.create_user('sister.bia', password='Uma-senha-segura-123')
        self.owner.groups.add(sisters)
        self.other_sister.groups.add(sisters)
        self.owner.refresh_from_db()
        self.other_sister.refresh_from_db()
        self.owned_lesson = Lesson.objects.create(
            title='Aula da Ana',
            description='Conteúdo da Ana',
            main_audio='lessons/audio/ana.mp3',
            author=self.owner,
        )
        self.other_lesson = Lesson.objects.create(
            title='Aula da Bia',
            description='Conteúdo da Bia',
            main_audio='lessons/audio/bia.mp3',
            author=self.other_sister,
        )
        self.other_conversation = Conversation.objects.create(lesson=self.other_lesson, title='Diálogo da Bia')

    def test_sister_receives_content_permissions(self):
        self.assertTrue(self.owner.is_staff)
        self.assertTrue(self.owner.has_perm('lessons.add_lesson'))
        self.assertTrue(self.owner.has_perm('lessons.change_conversation'))
        self.assertFalse(self.owner.has_perm('accounts.change_user'))

    def test_sister_only_sees_and_edits_own_lessons(self):
        self.client.force_login(self.owner)

        response = self.client.get(reverse('admin:lessons_lesson_changelist'))
        self.assertContains(response, self.owned_lesson.title)
        self.assertNotContains(response, self.other_lesson.title)

        forbidden_lesson = self.client.get(
            reverse('admin:lessons_lesson_change', args=[self.other_lesson.pk])
        )
        forbidden_conversation = self.client.get(
            reverse('admin:lessons_conversation_change', args=[self.other_conversation.pk])
        )
        self.assertEqual(forbidden_lesson.status_code, 403)
        self.assertEqual(forbidden_conversation.status_code, 403)
