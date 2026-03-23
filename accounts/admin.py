from django.contrib import admin

from .models import Users


@admin.register(Users)
class UsersAdmin(admin.ModelAdmin):
    # Admin-ро васеъ кардем, то role ва permission-ҳо дар lecture осон нишон дода шаванд.
    list_display = ('id', 'username', 'email', 'is_email_verified', 'display_roles')
    search_fields = ('username', 'email')
    filter_horizontal = ('groups', 'user_permissions')

    def display_roles(self, obj):
        return ', '.join(obj.get_role_names()) or 'No role'

    display_roles.short_description = 'Roles'
