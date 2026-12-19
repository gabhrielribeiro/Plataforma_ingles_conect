from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import path, reverse

from accounts.roles import SISTERS_GROUP

from .models import Conversation, DialogueLine, Lesson, LessonSection, VocabularyItem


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


class LessonSectionInline(admin.TabularInline):
    model = LessonSection
    extra = 1
    fields = ('title', 'order')
    show_change_link = True


class VocabularyInline(admin.TabularInline):
    model = VocabularyItem
    fk_name = 'section'
    extra = 1
    fields = ('english', 'portuguese', 'audio', 'order')


class ConversationInline(admin.TabularInline):
    model = Conversation
    fk_name = 'section'
    extra = 1
    fields = ('title', 'order')
    show_change_link = True


class DialogueLineInline(admin.StackedInline):
    model = DialogueLine
    extra = 1
    fields = ('character', 'english_text', 'portuguese_translation', 'audio', 'order')


@admin.register(Lesson)
class LessonAdmin(OwnedContentAdmin):
    change_form_template = 'admin/lessons/lesson/change_form.html'
    list_display = ('title', 'author', 'is_published', 'updated_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'description', 'author__username')
    list_select_related = ('author',)
    inlines = (LessonSectionInline,)

    def get_fields(self, request, obj=None):
        fields = ('title', 'description', 'cover_image', 'main_audio', 'is_published')
        if request.user.is_superuser:
            return (*fields, 'author')
        return fields

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        if not form.instance.sections.exists():
            LessonSection.objects.create(
                lesson=form.instance,
                title='Conteúdo principal',
                order=1,
            )


@admin.register(LessonSection)
class LessonSectionAdmin(OwnedContentAdmin):
    owner_lookup = 'lesson__author'
    change_form_template = 'admin/lessons/lessonsection/change_form.html'
    list_display = ('title', 'lesson', 'order')
    list_filter = ('lesson',)
    search_fields = ('title', 'lesson__title')
    list_select_related = ('lesson', 'lesson__author')
    inlines = (VocabularyInline, ConversationInline)

    def get_urls(self):
        custom_urls = [
            path(
                '<path:object_id>/vocabulary/',
                self.admin_site.admin_view(self.vocabulary_view),
                name='lessons_lessonsection_vocabulary_bulk',
            ),
        ]
        return custom_urls + super().get_urls()

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'lesson' and not request.user.is_superuser:
            kwargs['queryset'] = Lesson.objects.filter(author=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            if not Lesson.objects.filter(pk=obj.lesson_id, author=request.user).exists():
                raise PermissionDenied
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for deleted in formset.deleted_objects:
            deleted.delete()
        for instance in instances:
            if isinstance(instance, (VocabularyItem, Conversation)):
                instance.lesson = form.instance.lesson
            instance.save()
        formset.save_m2m()

    def vocabulary_view(self, request, object_id):
        section = self.get_object(request, object_id)
        if section is None:
            raise Http404
        if not self.has_change_permission(request, section):
            raise PermissionDenied

        lesson = section.lesson
        errors = []
        if request.method == 'POST':
            action = request.POST.get('action')

            if action == 'import':
                raw_text = request.POST.get('vocabulary_text', '')
                parsed = []
                for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
                    line = raw_line.strip()
                    if not line:
                        continue
                    if line.count('|') != 1:
                        errors.append(f'Linha {line_number}: use o formato Palavra | Tradução.')
                        continue
                    english, portuguese = (part.strip() for part in line.split('|', 1))
                    if not english or not portuguese:
                        errors.append(f'Linha {line_number}: palavra e tradução são obrigatórias.')
                        continue
                    if len(english) > 160 or len(portuguese) > 160:
                        errors.append(f'Linha {line_number}: cada campo deve ter no máximo 160 caracteres.')
                        continue
                    parsed.append((english, portuguese))

                if not parsed and not errors:
                    errors.append('Digite pelo menos um vocabulário para importar.')

                if not errors:
                    try:
                        field = VocabularyItem._meta.get_field('audio')
                        next_order = (
                            section.vocabulary_items.order_by('-order')
                            .values_list('order', flat=True)
                            .first() or 0
                        )
                        new_items = []
                        for index, (english, portuguese) in enumerate(parsed):
                            item = VocabularyItem(
                                lesson=lesson,
                                section=section,
                                english=english,
                                portuguese=portuguese,
                                order=next_order + index + 1,
                            )
                            uploaded_audio = request.FILES.get(f'audio_{index}')
                            if uploaded_audio:
                                item.audio = field.clean(uploaded_audio, item)
                            new_items.append(item)

                        with transaction.atomic():
                            for item in new_items:
                                item.save()
                        messages.success(request, f'{len(new_items)} vocabulário(s) importado(s) com sucesso.')
                        return redirect(reverse('admin:lessons_lessonsection_vocabulary_bulk', args=[section.pk]))
                    except ValidationError as exc:
                        errors.extend(exc.messages)
                    except Exception:
                        errors.append('Não foi possível concluir a importação. Verifique os arquivos e tente novamente.')

            elif action in ('update_audio', 'remove_audio'):
                item = section.vocabulary_items.filter(pk=request.POST.get('item_id')).first()
                if item is None:
                    raise Http404
                if action == 'remove_audio':
                    if item.audio:
                        item.audio = ''
                        item.save(update_fields=['audio'])
                        messages.success(request, f'Áudio de “{item.english}” removido.')
                else:
                    uploaded_audio = request.FILES.get('audio_file')
                    if not uploaded_audio:
                        errors.append('Selecione um arquivo de áudio.')
                    else:
                        try:
                            field = VocabularyItem._meta.get_field('audio')
                            item.audio = field.clean(uploaded_audio, item)
                            item.save(update_fields=['audio'])
                            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                                return JsonResponse({
                                    'success': True,
                                    'audio_url': item.audio.url,
                                    'message': f'Áudio de “{item.english}” salvo com sucesso.',
                                })
                            messages.success(request, f'Áudio de “{item.english}” atualizado.')
                            return redirect(reverse('admin:lessons_lessonsection_vocabulary_bulk', args=[section.pk]))
                        except ValidationError as exc:
                            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                                return JsonResponse({'success': False, 'message': ' '.join(exc.messages)}, status=400)
                            errors.extend(exc.messages)

        context = {
            **self.admin_site.each_context(request),
            'opts': self.model._meta,
            'title': f'Vocabulário — {lesson.title} / {section.title}',
            'lesson': lesson,
            'section': section,
            'items': section.vocabulary_items.all(),
            'errors': errors,
            'vocabulary_text': request.POST.get('vocabulary_text', '') if request.method == 'POST' else '',
            'original': section,
            'has_view_permission': self.has_view_permission(request, section),
            'has_change_permission': True,
        }
        return render(request, 'admin/lessons/lesson/vocabulary_bulk.html', context)


@admin.register(Conversation)
class ConversationAdmin(OwnedContentAdmin):
    owner_lookup = 'lesson__author'
    list_display = ('title', 'lesson', 'section', 'order')
    search_fields = ('title', 'lesson__title', 'section__title')
    list_select_related = ('lesson', 'lesson__author', 'section')
    inlines = (DialogueLineInline,)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if not request.user.is_superuser and db_field.name == 'lesson':
            kwargs['queryset'] = Lesson.objects.filter(author=request.user)
        elif not request.user.is_superuser and db_field.name == 'section':
            kwargs['queryset'] = LessonSection.objects.filter(lesson__author=request.user)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if obj.section_id:
            obj.lesson = obj.section.lesson
        if not request.user.is_superuser and not Lesson.objects.filter(pk=obj.lesson_id, author=request.user).exists():
            raise PermissionDenied
        super().save_model(request, obj, form, change)
