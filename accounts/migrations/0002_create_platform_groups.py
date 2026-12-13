from django.db import migrations


def create_platform_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    for name in ('Students', 'Sisters'):
        Group.objects.get_or_create(name=name)


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_platform_groups, migrations.RunPython.noop),
    ]
