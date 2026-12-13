from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .roles import SISTERS_GROUP, STUDENTS_GROUP


User = get_user_model()


class StudentRegistrationTests(TestCase):
    def test_public_registration_creates_a_non_staff_user(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'ana.aluna',
                'first_name': 'Ana',
                'last_name': 'Silva',
                'email': 'ana@example.com',
                'password1': 'Uma-senha-segura-123',
                'password2': 'Uma-senha-segura-123',
            },
            follow=True,
        )

        user = User.objects.get(username='ana.aluna')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password('Uma-senha-segura-123'))
        self.assertTrue(user.groups.filter(name=STUDENTS_GROUP).exists())
        self.assertContains(response, 'Boas-vindas ao EnglishConnect')

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user('ana', 'ana@example.com', 'Uma-senha-segura-123')

        response = self.client.post(
            reverse('register'),
            {
                'username': 'outra-ana',
                'email': 'ANA@example.com',
                'password1': 'Uma-senha-segura-123',
                'password2': 'Uma-senha-segura-123',
            },
        )

        self.assertContains(response, 'Já existe uma conta com este e-mail.')


class AdminRoleProtectionTests(TestCase):
    def setUp(self):
        self.sister = User.objects.create_user('sister.maria', password='Uma-senha-segura-123')
        self.sisters_group = Group.objects.get(name=SISTERS_GROUP)

    def test_sister_group_grants_admin_access_but_not_user_or_group_management(self):
        self.sister.groups.add(self.sisters_group)
        self.sister.refresh_from_db()
        self.assertTrue(self.sister.is_staff)

        self.client.force_login(self.sister)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:accounts_user_changelist')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:auth_group_changelist')).status_code, 403)

    def test_removing_sister_group_revokes_admin_access(self):
        self.sister.groups.add(self.sisters_group)
        self.sister.groups.remove(self.sisters_group)
        self.sister.refresh_from_db()

        self.assertFalse(self.sister.is_staff)
