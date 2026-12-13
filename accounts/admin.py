from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group

from .models import User
from .roles import sync_staff_status


class SuperuserOnlyAdmin:
    """Protege usuários e grupos mesmo se permissões forem dadas por engano."""

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser


@admin.register(User)
class EnglishConnectUserAdmin(SuperuserOnlyAdmin, UserAdmin):
    """Administra contas, mantendo o acesso administrativo derivado do grupo."""

    list_display = ('username', 'email', 'first_name', 'last_name', 'role_summary', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'groups')
    readonly_fields = ('is_staff', 'last_login', 'date_joined')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informações pessoais', {'fields': ('first_name', 'last_name', 'email')}),
        ('Acesso à plataforma', {'fields': ('is_active', 'groups', 'user_permissions')}),
        ('Status administrativo', {'fields': ('is_staff', 'is_superuser')}),
        ('Datas importantes', {'fields': ('last_login', 'date_joined')}),
    )

    @admin.display(description='Grupo')
    def role_summary(self, obj):
        return ', '.join(obj.groups.values_list('name', flat=True)) or 'Sem grupo'

    def save_model(self, request, obj, form, change):
        # O campo is_staff não é escolhido manualmente: ele acompanha Sisters
        # (ou superusuário).
        sync_staff_status(obj, save=False)
        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        sync_staff_status(form.instance)


admin.site.unregister(Group)


@admin.register(Group)
class EnglishConnectGroupAdmin(SuperuserOnlyAdmin, GroupAdmin):
    """Somente superusuários podem mudar grupos e permissões."""

    pass

# Register your models here.
