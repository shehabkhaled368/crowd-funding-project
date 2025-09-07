from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Profile

# Register your models here.

# Profile Inline
class ProfileInline(admin.StackedInline):   
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'

# Extend UserAdmin
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)

# Unregister the original User admin
admin.site.unregister(User)
# Register the new one
admin.site.register(User, UserAdmin)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'email_verified', 'city')
    search_fields = ('user__username', 'user__email', 'phone_number')