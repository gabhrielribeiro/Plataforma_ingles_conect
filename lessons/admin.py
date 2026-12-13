from django.contrib import admin
from django.core.exceptions import PermissionDenied

from accounts.roles import SISTERS_GROUP

from .models import Conversation, DialogueLine, Lesson, VocabularyItem


def is_sister(user):
    return user.is_active and user.is_staff and user.groups.filter(name=SISTERS_GROUP).exists()


class OwnedContentAdmin(admin.ModelAdmin):
    """Aplica a autoria da aula em consultas e operações do Django Admin."""

    owner_lookup = 'author'

    def _has_model_permission(self, request, action):
        if request.user.is_superuser:
            return True
        permission = f'{self.opts.app_label}.{action}_{self.opts.model_name}'
        return is_sister(request.user) and request.user.has_perm(permission)

    def has_module_permission(self, request):
        return self._has_model_permission(request, 'view')

    def has_view_permission(self, request, obj=None):
        if not self._has_model_permission(request, 'view'):
            return False
        return obj is None or self._object_belongs_to_user(request, obj)

    def has_add_permission(self, request):
        return self._has_model_permission(request, 'add')

    def has_change_permission(self, request, obj=None):
        if not self._has_model_permission(request, 'change'):
            return False
        return obj is None or self._object_belongs_to_user(request, obj)

    def has_delete_permission(self, request, obj=None):
        if not self._has_model_permission(request, 'delete'):
            return False
        return obj is None or self._object_belongs_to_user(request, obj)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        return queryset.filter(**{self.owner_lookup: request.user})

    def _object_belongs_to_user(self, request, obj):
        if request.user.is_superuser:
            return True
        return self.get_queryset(request).filter(pk=obj.pk).exists()


class VocabularyInline(admin.TabularInline):
    model = VocabularyItem
    extra = 1
    fields = ('english', 'portuguese', 'audio', 'order')


class ConversationInline(admin.TabularInline):
    model = Conversation
    extra = 1
    fields = ('title', 'order')


class DialogueLineInline(admin.StackedInline):
    model = DialogueLine
    extra = 1
    fields = ('character', 'english_text', 'portuguese_translation', 'audio', 'order')


@admin.register(Lesson)
class LessonAdmin(OwnedContentAdmin):
    list_display = ('title', 'author', 'is_published', 'updated_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'description', 'author__username')
    list_select_related = ('author',)
    inlines = (VocabularyInline, ConversationInline)

    def get_fields(self, request, obj=None):
        fields = ('title', 'description', 'cover_image', 'main_audio', 'is_published')
        if request.user.is_superuser:
            return (*fields, 'author')
        return fields

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(Conversation)
class ConversationAdmin(OwnedContentAdmin):
    owner_lookup = 'lesson__author'
    list_display = ('title', 'lesson', 'order')
    search_fields = ('title', 'lesson__title')
    list_select_related = ('lesson', 'lesson__author')
    inlines = (DialogueLineInline,)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'lesson' and not request.user.is_superuser:
            kwargs['queryset'] = Lesson.objects.filter(author=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser and not Lesson.objects.filter(pk=obj.lesson_id, author=request.user).exists():
            raise PermissionDenied
        super().save_model(request, obj, form, change)

# Register your models here.
