from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from accounts.roles import SISTERS_GROUP
from core.validators import validate_audio_file, validate_image_file

from .models import Conversation, DialogueLine, Lesson, LessonSection, VocabularyItem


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



class BulkVocabularyAdminTests(TestCase):
    def setUp(self):
        sisters = Group.objects.get(name=SISTERS_GROUP)
        self.owner = User.objects.create_user('sister.vocab', password='Uma-senha-segura-123')
        self.owner.groups.add(sisters)
        self.owner.refresh_from_db()
        self.lesson = Lesson.objects.create(
            title='Vocabulário em massa',
            description='Teste',
            main_audio='lessons/audio/teste.mp3',
            author=self.owner,
        )
        self.section = LessonSection.objects.create(lesson=self.lesson, title='Memorize Vocabulary', order=1)
        self.url = reverse('admin:lessons_lessonsection_vocabulary_bulk', args=[self.section.pk])

    def test_imports_multiple_words_without_audio(self):
        self.client.force_login(self.owner)

        response = self.client.post(self.url, {
            'action': 'import',
            'vocabulary_text': 'Bedroom | Quarto\\nBathroom | Banheiro\\n\\nBed | Cama',
        })

        self.assertEqual(response.status_code, 302)
        items = list(self.section.vocabulary_items.order_by('order'))
        self.assertEqual(len(items), 3)
        self.assertEqual([item.english for item in items], ['Bedroom', 'Bathroom', 'Bed'])
        self.assertTrue(all(not item.audio for item in items))
        self.assertEqual([item.order for item in items], [1, 2, 3])

    def test_invalid_line_does_not_create_partial_records(self):
        self.client.force_login(self.owner)

        response = self.client.post(self.url, {
            'action': 'import',
            'vocabulary_text': 'Bedroom | Quarto\\nLinha sem separador',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.section.vocabulary_items.count(), 0)
        self.assertContains(response, 'Linha 2')

    def test_teacher_cannot_manage_another_teachers_vocabulary(self):
        another_teacher = User.objects.create_user('sister.outro', password='Uma-senha-segura-123')
        another_teacher.groups.add(Group.objects.get(name=SISTERS_GROUP))
        another_lesson = Lesson.objects.create(
            title='Aula de outra professora',
            description='Teste',
            main_audio='lessons/audio/outra.mp3',
            author=another_teacher,
        )
        another_section = LessonSection.objects.create(
            lesson=another_lesson,
            title='Seção da outra professora',
            order=1,
        )
        self.client.force_login(self.owner)

        response = self.client.get(reverse('admin:lessons_lessonsection_vocabulary_bulk', args=[another_section.pk]))

        self.assertEqual(response.status_code, 403)



class LessonSectionDisplayTests(TestCase):
    def setUp(self):
        sisters = Group.objects.get(name=SISTERS_GROUP)
        self.teacher = User.objects.create_user('sister.secoes', password='Uma-senha-segura-123')
        self.teacher.groups.add(sisters)
        self.teacher.refresh_from_db()
        self.lesson = Lesson.objects.create(
            title='Lesson 22 — Community',
            description='Pedir e dar direções.',
            main_audio='lessons/audio/community.mp3',
            author=self.teacher,
            is_published=True,
        )
        self.first_section = LessonSection.objects.create(
            lesson=self.lesson,
            title='Memorize Vocabulary',
            order=1,
        )
        self.second_section = LessonSection.objects.create(
            lesson=self.lesson,
            title='New Vocabulary',
            order=2,
        )
        VocabularyItem.objects.create(
            lesson=self.lesson,
            section=self.first_section,
            english='bank',
            portuguese='banco',
        )
        VocabularyItem.objects.create(
            lesson=self.lesson,
            section=self.second_section,
            english='bakery',
            portuguese='padaria',
        )
        conversation = Conversation.objects.create(
            lesson=self.lesson,
            section=self.second_section,
            title='Where is the bank?',
        )
        DialogueLine.objects.create(
            conversation=conversation,
            character='A',
            english_text='Where is the bank?',
            portuguese_translation='Onde fica o banco?',
        )

    def test_lesson_page_keeps_each_section_separate_and_in_order(self):
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('lesson_detail', args=[self.lesson.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Memorize Vocabulary')
        self.assertContains(response, 'New Vocabulary')
        self.assertContains(response, 'bank')
        self.assertContains(response, 'bakery')
        self.assertContains(response, 'Where is the bank?')
        page = response.content.decode()
        self.assertLess(page.index('Memorize Vocabulary'), page.index('New Vocabulary'))

    def test_section_admin_exposes_bulk_vocabulary_action(self):
        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('admin:lessons_lessonsection_change', args=[self.first_section.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cadastro de vocabulário em massa')
