from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from apps.institutions.models import Campus, Department, Institution
from .models import User

@admin.register(User)
class TDPMSUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Tenant", {"fields": ("role", "institution", "campus", "department")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Tenant", {"fields": ("email", "role", "institution")}),)

admin.site.register([Institution, Campus, Department])
