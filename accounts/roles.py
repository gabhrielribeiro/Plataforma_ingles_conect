from django.contrib.auth.models import Group


STUDENTS_GROUP = 'Students'
SISTERS_GROUP = 'Sisters'
PLATFORM_GROUPS = (STUDENTS_GROUP, SISTERS_GROUP)


def get_or_create_role(name):
    """Obtém um grupo esperado, tolerando instalações ainda não migradas."""
    return Group.objects.get_or_create(name=name)[0]


def add_student_group(user):
    """Todo cadastro público começa exclusivamente como aluno."""
    user.groups.add(get_or_create_role(STUDENTS_GROUP))


def sync_staff_status(user, *, save=True):
    """Somente Sisters e superusuários podem acessar o Django Admin."""
    is_sister = user.pk and user.groups.filter(name=SISTERS_GROUP).exists()
    should_be_staff = bool(user.is_superuser or is_sister)

    if user.is_staff != should_be_staff:
        user.is_staff = should_be_staff
        if save and user.pk:
            user.save(update_fields=['is_staff'])

    return should_be_staff
