from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Application, Review, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительные данные', {'fields': ('full_name', 'phone', 'role')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные данные', {'fields': ('full_name', 'phone', 'email', 'role')}),
    )
    list_display = ('username', 'full_name', 'phone', 'email', 'role', 'is_staff')
    search_fields = ('username', 'full_name', 'phone', 'email')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('course_name', 'user', 'start_date', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('course_name', 'user__username', 'user__full_name')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('application', 'user', 'created_at')
    search_fields = ('text', 'user__username', 'application__course_name')
