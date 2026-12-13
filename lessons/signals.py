from django.db.models.signals import post_delete, post_migrate, pre_save
from django.dispatch import receiver

from accounts.roles import SISTERS_GROUP
from core.storage import media_files

from .models import Conversation, DialogueLine, Lesson, VocabularyItem


@receiver(post_migrate)
def grant_sister_content_permissions(sender, app_config, apps, **kwargs):
    """Concede às Sisters somente as permissões de conteúdo pedagógico."""
    if app_config.label != 'lessons':
        return

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    sisters, _ = Group.objects.get_or_create(name=SISTERS_GROUP)
    permissions = Permission.objects.filter(content_type__app_label='lessons')
    sisters.permissions.add(*permissions)


FILE_FIELDS = {
    Lesson: ('cover_image', 'main_audio'),
    VocabularyItem: ('audio',),
    DialogueLine: ('audio',),
}


@receiver(pre_save, sender=Lesson)
@receiver(pre_save, sender=VocabularyItem)
@receiver(pre_save, sender=DialogueLine)
def delete_replaced_file(sender, instance, **kwargs):
    if not instance.pk:
        return

    previous = sender.objects.filter(pk=instance.pk).first()
    if not previous:
        return

    for field_name in FILE_FIELDS[sender]:
        old_name = getattr(previous, field_name).name
        new_name = getattr(instance, field_name).name
        if old_name and old_name != new_name:
            media_files.delete(old_name)


@receiver(post_delete, sender=Lesson)
@receiver(post_delete, sender=VocabularyItem)
@receiver(post_delete, sender=DialogueLine)
def delete_uploaded_files(sender, instance, **kwargs):
    for field_name in FILE_FIELDS[sender]:
        media_files.delete(getattr(instance, field_name).name)
