from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active', 'is_superuser')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = UserAdmin.fieldsets + (
        ('Contact Info', {'fields': ('phone', 'address', 'city', 'country')}),
        ('Additional Info', {'fields': ('profile_picture',)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Contact Info', {'fields': ('phone', 'address', 'city', 'country')}),
    )


admin.site.register(User, CustomUserAdmin)