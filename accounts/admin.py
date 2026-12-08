from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (("VoltWise details", {"fields": ("phone", "role", "organization")}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + (("VoltWise details", {"fields": ("email", "phone", "role", "organization")}),)
    list_display = ("username", "email", "first_name", "last_name", "role", "is_staff")
    search_fields = ("username", "email", "organization")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "job_title", "notification_opt_in", "updated_at")
    search_fields = ("user__username", "user__email")
