"""Pequena fachada para o armazenamento de mídia.

Os modelos usam o storage padrão do Django. Alterar a configuração ``STORAGES``
permite trocar o disco local por um fornecedor externo sem mudar os modelos.
"""

from django.core.files.storage import storages


def get_media_storage():
    return storages['default']


class MediaFiles:
    def save(self, name, content):
        return get_media_storage().save(name, content)

    def open(self, name, mode='rb'):
        return get_media_storage().open(name, mode)

    def delete(self, name):
        if name:
            get_media_storage().delete(name)

    def url(self, name):
        return get_media_storage().url(name)


media_files = MediaFiles()
