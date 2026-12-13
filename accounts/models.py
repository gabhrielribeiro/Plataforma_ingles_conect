from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Usuário base da plataforma, extensível sem trocar a autenticação depois."""

    class Meta:
        verbose_name = 'usuário'
        verbose_name_plural = 'usuários'
