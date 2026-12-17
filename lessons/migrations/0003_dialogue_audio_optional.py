from django.db import migrations, models
import core.storage
import core.validators
import lessons.models


class Migration(migrations.Migration):

    dependencies = [
        ('lessons', '0002_vocabulary_audio_optional'),
    ]

    operations = [
        migrations.AlterField(
            model_name='dialogueline',
            name='audio',
            field=models.FileField(
                blank=True,
                storage=core.storage.get_media_storage,
                upload_to=lessons.models.dialogue_audio_upload_path,
                validators=[core.validators.validate_audio_file],
                verbose_name='áudio da frase',
            ),
        ),
    ]
