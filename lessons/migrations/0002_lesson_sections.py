from django.db import migrations, models
import django.db.models.deletion


def attach_existing_content_to_first_section(apps, schema_editor):
    Lesson = apps.get_model('lessons', 'Lesson')
    LessonSection = apps.get_model('lessons', 'LessonSection')
    VocabularyItem = apps.get_model('lessons', 'VocabularyItem')
    Conversation = apps.get_model('lessons', 'Conversation')
    database = schema_editor.connection.alias

    for lesson in Lesson.objects.using(database).all().iterator():
        section, _ = LessonSection.objects.using(database).get_or_create(
            lesson_id=lesson.pk,
            order=1,
            defaults={'title': 'Conteúdo principal'},
        )
        VocabularyItem.objects.using(database).filter(
            lesson_id=lesson.pk,
            section__isnull=True,
        ).update(section_id=section.pk)
        Conversation.objects.using(database).filter(
            lesson_id=lesson.pk,
            section__isnull=True,
        ).update(section_id=section.pk)


class Migration(migrations.Migration):
    dependencies = [
        ('lessons', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='LessonSection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(default='Vocabulário e conversação', max_length=200, verbose_name='título da seção')),
                ('order', models.PositiveIntegerField(default=1, verbose_name='ordem')),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sections', to='lessons.lesson', verbose_name='aula')),
            ],
            options={
                'verbose_name': 'seção da aula',
                'verbose_name_plural': 'seções da aula',
                'ordering': ('order', 'id'),
            },
        ),
        migrations.AddField(
            model_name='vocabularyitem',
            name='section',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='vocabulary_items', to='lessons.lessonsection', verbose_name='seção'),
        ),
        migrations.AddField(
            model_name='conversation',
            name='section',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='conversations', to='lessons.lessonsection', verbose_name='seção'),
        ),
        migrations.RunPython(attach_existing_content_to_first_section, migrations.RunPython.noop),
    ]
