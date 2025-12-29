"""
Django admin configuration for resume_generator project.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Template, Resume, Conversation, Suggestion, Export


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'is_premium', 'created_at')
    list_filter = ('is_active', 'is_premium', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    readonly_fields = ('id', 'created_at')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'template', 'updated_at')
    list_filter = ('template', 'created_at', 'updated_at')
    search_fields = ('title', 'user__username', 'user__email')
    ordering = ('-updated_at',)
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('resume', 'user', 'current_step', 'is_completed', 'updated_at')
    list_filter = ('is_completed', 'current_step', 'created_at', 'updated_at')
    search_fields = ('resume__title', 'user__username')
    ordering = ('-updated_at',)
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ('resume', 'section', 'suggestion_type', 'confidence_score', 'is_applied', 'created_at')
    list_filter = ('section', 'suggestion_type', 'is_applied', 'created_at')
    search_fields = ('resume__title', 'original_text', 'suggested_text')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at')


@admin.register(Export)
class ExportAdmin(admin.ModelAdmin):
    list_display = ('resume', 'user', 'format', 'file_size', 'download_count', 'created_at')
    list_filter = ('format', 'created_at')
    search_fields = ('resume__title', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at')