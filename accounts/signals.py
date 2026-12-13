from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from .models import User
from .roles import sync_staff_status


@receiver(m2m_changed, sender=User.groups.through)
def sync_admin_access_from_groups(sender, instance, action, **kwargs):
    """Atualiza o acesso ao Admin ao adicionar ou remover grupos no backend."""
    if action in {'post_add', 'post_remove', 'post_clear'}:
        sync_staff_status(instance)
