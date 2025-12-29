"""
URL configuration for resume_generator app.
"""
from django.urls import path
from . import views

app_name = 'resume_generator'

urlpatterns = [
    # Root URL - homepage
    path('', views.home, name='home'),
    
    # Authentication URLs
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Resume URLs
    path('resume/', views.resume_list, name='resume_list'),
    path('resume/create/', views.resume_create, name='resume_create'),
    path('resume/<uuid:id>/', views.resume_detail, name='resume_detail'),
    path('resume/<uuid:id>/edit/', views.resume_edit, name='resume_edit'),
    path('resume/<uuid:id>/delete/', views.resume_delete, name='resume_delete'),
    path('resume/<uuid:id>/preview/', views.resume_preview, name='resume_preview'),
    path('resume/<uuid:id>/suggestions/', views.suggestions, name='suggestions'),
    
    # Template URLs
    path('templates/', views.template_list, name='template_list'),
    path('templates/<uuid:id>/', views.template_detail, name='template_detail'),
    path('resume/<uuid:resume_id>/apply-template/<uuid:template_id>/', views.apply_template, name='apply_template'),
    path('api/templates/<uuid:id>/', views.api_template_detail, name='api_template_detail'),
    
    # Chat URLs
    path('chat/', views.chat_home, name='chat_home'),
    path('api/chat/start/', views.api_chat_start, name='api_chat_start'),
    path('api/chat/message/', views.api_chat_message, name='api_chat_message'),
    path('api/chat/history/<uuid:conversation_id>/', views.api_chat_history, name='api_chat_history'),
    
    # Suggestion URLs
    path('api/suggestions/generate/', views.api_suggestions_generate, name='api_suggestions_generate'),
    path('api/suggestions/<uuid:id>/apply/', views.api_suggestion_apply, name='api_suggestion_apply'),
    path('api/suggestions/<uuid:id>/undo/', views.api_suggestion_undo, name='api_suggestion_undo'),
    path('api/suggestions/<uuid:id>/reject/', views.api_suggestion_reject, name='api_suggestion_reject'),
    path('api/resumes/<uuid:id>/analyze/', views.api_resume_analyze, name='api_resume_analyze'),
    
    # Export URLs
    path('api/export/pdf/', views.api_export_pdf, name='api_export_pdf'),
    path('api/export/word/', views.api_export_word, name='api_export_word'),
    path('api/exports/history/', views.api_exports_history, name='api_exports_history'),
    path('api/exports/<uuid:id>/', views.api_export_delete, name='api_export_delete'),
    path('download/<path:file_path>/', views.download_file, name='download_file'),
    path('api/resumes/<uuid:id>/preview/', views.api_resume_preview, name='api_resume_preview'),
]