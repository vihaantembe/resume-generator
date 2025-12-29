"""
Django views for resume_generator project.
"""
import json
import logging
import os
import uuid
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import User, Resume, Template, Conversation, Suggestion, Export
from .forms import CustomUserCreationForm, ResumeForm
from .services.chat_service import ChatService
from .services.ai_service import AIService
from .services.template_service import TemplateService
from .services.export_service import ExportService

logger = logging.getLogger(__name__)


# Home and Authentication Views
def home(request):
    """Home page view."""
    if request.user.is_authenticated:
        return redirect('resume_list')
    return render(request, 'home.html')


def register(request):
    """User registration view."""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info(f"New user registered: {user.username}")
            return redirect('resume_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    """User login view."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            logger.info(f"User logged in: {user.username}")
            return redirect('resume_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


@login_required
def logout_view(request):
    """User logout view."""
    username = request.user.username
    logout(request)
    logger.info(f"User logged out: {username}")
    return redirect('home')


# Resume Views
@login_required
def resume_list(request):
    """List all resumes for the current user."""
    resumes = Resume.objects.filter(user=request.user)
    return render(request, 'resume_list.html', {'resumes': resumes})


@login_required
def resume_create(request):
    """Create a new resume."""
    if request.method == 'POST':
        form = ResumeForm(request.POST)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            # Set default template if none selected
            if not resume.template_id:
                resume.template = Template.objects.filter(is_active=True).first()
            resume.save()
            logger.info(f"Resume created: {resume.title} by {request.user.username}")
            return redirect('chat_home', resume_id=resume.id)
    else:
        form = ResumeForm()
        # Set template queryset
        form.fields['template'].queryset = Template.objects.filter(is_active=True)
    
    return render(request, 'resume_create.html', {'form': form})


@login_required
def resume_detail(request, id):
    """View resume details."""
    resume = get_object_or_404(Resume, id=id, user=request.user)
    return render(request, 'resume_detail.html', {'resume': resume})


@login_required
def resume_edit(request, id):
    """Edit a resume."""
    resume = get_object_or_404(Resume, id=id, user=request.user)
    if request.method == 'POST':
        form = ResumeForm(request.POST, instance=resume)
        if form.is_valid():
            form.save()
            logger.info(f"Resume updated: {resume.title} by {request.user.username}")
            return redirect('resume_detail', id=resume.id)
    else:
        form = ResumeForm(instance=resume)
        form.fields['template'].queryset = Template.objects.filter(is_active=True)
    
    return render(request, 'resume_edit.html', {'form': form, 'resume': resume})


@login_required
def resume_delete(request, id):
    """Delete a resume."""
    resume = get_object_or_404(Resume, id=id, user=request.user)
    if request.method == 'POST':
        title = resume.title
        resume.delete()
        logger.info(f"Resume deleted: {title} by {request.user.username}")
        return redirect('resume_list')
    return render(request, 'resume_delete.html', {'resume': resume})


@login_required
def resume_preview(request, id):
    """Preview a resume."""
    resume = get_object_or_404(Resume, id=id, user=request.user)
    return render(request, 'resume_preview.html', {'resume': resume})


@login_required
def suggestions(request, id):
    """View and manage AI suggestions for a resume."""
    resume = get_object_or_404(Resume, id=id, user=request.user)
    suggestions = Suggestion.objects.filter(resume=resume).order_by('-created_at')
    
    return render(request, 'suggestions.html', {
        'resume': resume,
        'suggestions': suggestions
    })


# Template Views
@login_required
def template_list(request):
    """List all available templates."""
    templates = Template.objects.filter(is_active=True)
    return render(request, 'template_list.html', {'templates': templates})


@login_required
def template_detail(request, id):
    """View template details."""
    template = get_object_or_404(Template, id=id, is_active=True)
    return render(request, 'template_detail.html', {'template': template})


@login_required
def apply_template(request, resume_id, template_id):
    """Apply a template to a resume."""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    template = get_object_or_404(Template, id=template_id, is_active=True)
    
    resume.template = template
    resume.save()
    
    logger.info(f"Template applied: {template.name} to {resume.title} by {request.user.username}")
    return redirect('resume_preview', id=resume.id)


# Chat Views
@login_required
def chat_home(request):
    """Chat interface home page."""
    # Get or create a default resume for the user
    resume = Resume.objects.filter(user=request.user).first()
    if not resume:
        # Create a default resume if none exists
        default_template = Template.objects.filter(is_active=True).first()
        resume = Resume.objects.create(
            user=request.user,
            template=default_template or Template.objects.create(
                name="Default Template",
                css_styles="body { font-family: Arial, sans-serif; }",
                html_structure="<html><body>{{ content }}</body></html>"
            ),
            title="My Resume"
        )
    
    # Get or create a conversation for this resume
    conversation = Conversation.objects.filter(resume=resume).first()
    if not conversation:
        conversation = Conversation.objects.create(
            user=request.user,
            resume=resume,
            current_step='welcome'
        )
    
    return render(request, 'chat.html', {
        'resume': resume,
        'conversation': conversation
    })


# API Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_chat_start(request):
    """Start a new chat conversation."""
    try:
        data = json.loads(request.body)
        resume_title = data.get('resume_title', 'My Resume')
        
        # Create a new resume
        default_template = Template.objects.filter(is_active=True).first()
        resume = Resume.objects.create(
            user=request.user,
            template=default_template,
            title=resume_title
        )
        
        # Create a new conversation
        conversation = Conversation.objects.create(
            user=request.user,
            resume=resume,
            current_step='welcome'
        )
        
        # Get initial message from chat service
        chat_service = ChatService()
        message = chat_service.get_welcome_message()
        
        # Add the bot message to conversation
        conversation.messages.append({
            'id': str(uuid.uuid4()),
            'type': 'bot',
            'content': message,
            'timestamp': timezone.now().isoformat()
        })
        conversation.save()
        
        return JsonResponse({
            'success': True,
            'conversation_id': str(conversation.id),
            'message': conversation.messages[-1],
            'current_step': conversation.current_step
        })
    
    except Exception as e:
        logger.error(f"Error starting chat: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'CHAT_START_ERROR',
                'message': 'Failed to start chat conversation'
            }
        }, status=400)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_chat_message(request):
    """Send a message and get AI response."""
    try:
        data = json.loads(request.body)
        conversation_id = data.get('conversation_id')
        user_message = data.get('message')
        
        conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
        
        # Add user message to conversation
        conversation.messages.append({
            'id': str(uuid.uuid4()),
            'type': 'user',
            'content': user_message,
            'timestamp': timezone.now().isoformat()
        })
        
        # Get AI response
        chat_service = ChatService()
        response = chat_service.process_message(conversation, user_message)
        
        # Add bot response to conversation
        conversation.messages.append({
            'id': str(uuid.uuid4()),
            'type': 'bot',
            'content': response['message'],
            'timestamp': timezone.now().isoformat()
        })
        
        # Update conversation state
        conversation.current_step = response.get('current_step', conversation.current_step)
        conversation.context.update(response.get('context', {}))
        
        # Update resume data if provided
        if 'resume_update' in response:
            resume = conversation.resume
            for section, data in response['resume_update'].items():
                if hasattr(resume, section):
                    setattr(resume, section, data)
                else:
                    # For JSON fields
                    if section in ['personal_info', 'experience', 'education', 'skills', 'projects']:
                        current_data = getattr(resume, section)
                        if isinstance(current_data, dict):
                            current_data.update(data)
                        else:
                            setattr(resume, section, data)
            resume.save()
        
        conversation.save()
        
        return JsonResponse({
            'success': True,
            'message': conversation.messages[-1],
            'current_step': conversation.current_step,
            'resume_update': response.get('resume_update', {})
        })
    
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'CHAT_MESSAGE_ERROR',
                'message': 'Failed to process message'
            }
        }, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_chat_history(request, conversation_id):
    """Get conversation history."""
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    
    return JsonResponse({
        'success': True,
        'conversation': {
            'id': str(conversation.id),
            'messages': conversation.messages,
            'current_step': conversation.current_step,
            'is_completed': conversation.is_completed
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_suggestions_generate(request):
    """Generate AI suggestions for resume."""
    try:
        data = json.loads(request.body)
        resume_id = data.get('resume_id')
        sections = data.get('sections', ['summary', 'experience'])
        focus_areas = data.get('focus_areas', ['action_verbs', 'quantification', 'keywords'])
        
        resume = get_object_or_404(Resume, id=resume_id, user=request.user)
        
        # Generate suggestions using AI service
        ai_service = AIService()
        suggestions_data = ai_service.generate_suggestions(resume, sections, focus_areas)
        
        # Save suggestions to database
        suggestions = []
        for suggestion_data in suggestions_data:
            suggestion = Suggestion.objects.create(
                resume=resume,
                section=suggestion_data['section'],
                original_text=suggestion_data['original_text'],
                suggested_text=suggestion_data['suggested_text'],
                explanation=suggestion_data.get('explanation', ''),
                confidence_score=suggestion_data.get('confidence_score'),
                suggestion_type=suggestion_data.get('suggestion_type', '')
            )
            suggestions.append({
                'id': str(suggestion.id),
                'section': suggestion.section,
                'original_text': suggestion.original_text,
                'suggested_text': suggestion.suggested_text,
                'explanation': suggestion.explanation,
                'confidence_score': suggestion.confidence_score,
                'suggestion_type': suggestion.suggestion_type
            })
        
        return JsonResponse({
            'success': True,
            'suggestions': suggestions,
            'generated_at': timezone.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error generating suggestions: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'SUGGESTION_GENERATION_ERROR',
                'message': 'Failed to generate suggestions'
            }
        }, status=400)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def api_suggestion_apply(request, id):
    """Apply a suggestion to resume."""
    try:
        suggestion = get_object_or_404(Suggestion, id=id, resume__user=request.user)
        
        # Apply suggestion to resume
        resume = suggestion.resume
        section = suggestion.section
        
        if hasattr(resume, section):
            # For direct fields like summary
            setattr(resume, section, suggestion.suggested_text)
        else:
            # For JSON fields
            if section in ['personal_info', 'experience', 'education', 'skills', 'projects']:
                current_data = getattr(resume, section)
                # Update the specific field in the JSON data
                # This is a simplified approach - in production, you'd need more sophisticated logic
                # to identify which specific part of the JSON to update
                if isinstance(current_data, list):
                    # Find and replace the matching item
                    for i, item in enumerate(current_data):
                        if isinstance(item, dict) and item.get('description') == suggestion.original_text:
                            current_data[i]['description'] = suggestion.suggested_text
                            break
                elif isinstance(current_data, dict):
                    # For personal_info, update the matching field
                    for key, value in current_data.items():
                        if value == suggestion.original_text:
                            current_data[key] = suggestion.suggested_text
                            break
        
        resume.save()
        suggestion.is_applied = True
        suggestion.save()
        
        logger.info(f"Suggestion applied: {suggestion.id} to resume {resume.title}")
        
        return JsonResponse({
            'success': True,
            'resume': {
                'id': str(resume.id),
                'updated_section': section,
                'updated_at': resume.updated_at.isoformat()
            },
            'suggestion': {
                'id': str(suggestion.id),
                'is_applied': True
            }
        })
    
    except Exception as e:
        logger.error(f"Error applying suggestion: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'SUGGESTION_APPLY_ERROR',
                'message': 'Failed to apply suggestion'
            }
        }, status=400)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def api_suggestion_undo(request, id):
    """Undo an applied suggestion."""
    try:
        suggestion = get_object_or_404(Suggestion, id=id, resume__user=request.user)
        
        if not suggestion.is_applied:
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'SUGGESTION_NOT_APPLIED',
                    'message': 'Suggestion has not been applied'
                }
            }, status=400)
        
        # Restore original text to resume
        resume = suggestion.resume
        section = suggestion.section
        
        if hasattr(resume, section):
            # For direct fields like summary
            setattr(resume, section, suggestion.original_text)
        else:
            # For JSON fields
            if section in ['personal_info', 'experience', 'education', 'skills', 'projects']:
                current_data = getattr(resume, section)
                # Update specific field in the JSON data
                if isinstance(current_data, list):
                    # Find and replace the matching item
                    for i, item in enumerate(current_data):
                        if isinstance(item, dict) and item.get('description') == suggestion.suggested_text:
                            current_data[i]['description'] = suggestion.original_text
                            break
                elif isinstance(current_data, dict):
                    # For personal_info, update the matching field
                    for key, value in current_data.items():
                        if value == suggestion.suggested_text:
                            current_data[key] = suggestion.original_text
                            break
        
        resume.save()
        suggestion.is_applied = False
        suggestion.save()
        
        logger.info(f"Suggestion undone: {suggestion.id} for resume {resume.title}")
        
        return JsonResponse({
            'success': True,
            'resume': {
                'id': str(resume.id),
                'updated_section': section,
                'updated_at': resume.updated_at.isoformat()
            },
            'suggestion': {
                'id': str(suggestion.id),
                'is_applied': False
            }
        })
    
    except Exception as e:
        logger.error(f"Error undoing suggestion: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'SUGGESTION_UNDO_ERROR',
                'message': 'Failed to undo suggestion'
            }
        }, status=400)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def api_suggestion_reject(request, id):
    """Reject a suggestion."""
    try:
        suggestion = get_object_or_404(Suggestion, id=id, resume__user=request.user)
        
        # Mark suggestion as rejected (or delete it)
        suggestion.delete()
        
        logger.info(f"Suggestion rejected: {id} for resume {suggestion.resume.title}")
        
        return JsonResponse({
            'success': True,
            'message': 'Suggestion rejected'
        })
    
    except Exception as e:
        logger.error(f"Error rejecting suggestion: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'SUGGESTION_REJECT_ERROR',
                'message': 'Failed to reject suggestion'
            }
        }, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_resume_analyze(request, id):
    """Analyze resume strength."""
    try:
        resume = get_object_or_404(Resume, id=id, user=request.user)
        
        # Analyze resume using AI service
        ai_service = AIService()
        analysis = ai_service.analyze_resume_strength(resume)
        
        return JsonResponse({
            'success': True,
            'analysis': analysis
        })
    
    except Exception as e:
        logger.error(f"Error analyzing resume: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'RESUME_ANALYSIS_ERROR',
                'message': 'Failed to analyze resume'
            }
        }, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_template_detail(request, id):
    """Get template details for preview."""
    try:
        template = get_object_or_404(Template, id=id, is_active=True)
        
        return JsonResponse({
            'success': True,
            'template': {
                'id': str(template.id),
                'name': template.name,
                'description': template.description,
                'css_styles': template.css_styles,
                'html_structure': template.html_structure,
                'thumbnail': template.thumbnail,
                'is_premium': template.is_premium
            }
        })
    
    except Exception as e:
        logger.error(f"Error getting template details: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'TEMPLATE_DETAIL_ERROR',
                'message': 'Failed to get template details'
            }
        }, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_resume_preview(request, id):
    """Get resume preview with template applied."""
    try:
        resume = get_object_or_404(Resume, id=id, user=request.user)
        
        # Generate preview HTML using template service
        template_service = TemplateService()
        html = template_service.render_resume_with_template(resume)
        
        return JsonResponse({
            'success': True,
            'html': html
        })
    
    except Exception as e:
        logger.error(f"Error generating resume preview: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'PREVIEW_GENERATION_ERROR',
                'message': 'Failed to generate preview'
            }
        }, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_exports_history(request):
    """Get export history for current user."""
    try:
        exports = Export.objects.filter(user=request.user).order_by('-created_at')
        
        exports_data = []
        for export in exports:
            exports_data.append({
                'id': str(export.id),
                'format': export.format,
                'file_name': os.path.basename(export.file_path),
                'file_size': export.file_size,
                'download_count': export.download_count,
                'created_at': export.created_at.isoformat(),
                'expires_at': export.expires_at.isoformat()
            })
        
        return JsonResponse({
            'success': True,
            'exports': exports_data
        })
    
    except Exception as e:
        logger.error(f"Error getting export history: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'EXPORT_HISTORY_ERROR',
                'message': 'Failed to get export history'
            }
        }, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def api_export_delete(request, id):
    """Delete an export."""
    try:
        export = get_object_or_404(Export, id=id, user=request.user)
        
        # Delete file
        import os
        from django.conf import settings
        
        file_path = os.path.join(settings.MEDIA_ROOT, export.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Delete database record
        export.delete()
        
        logger.info(f"Export deleted: {id} by {request.user.username}")
        
        return JsonResponse({
            'success': True,
            'message': 'Export deleted successfully'
        })
    
    except Exception as e:
        logger.error(f"Error deleting export: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'EXPORT_DELETE_ERROR',
                'message': 'Failed to delete export'
            }
        }, status=400)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_export_pdf(request):
    """Generate PDF export."""
    try:
        data = json.loads(request.body)
        resume_id = data.get('resume_id')
        options = data.get('options', {})
        
        resume = get_object_or_404(Resume, id=resume_id, user=request.user)
        
        # Generate PDF using export service
        export_service = ExportService()
        export = export_service.generate_pdf(resume, options, request.user)
        
        return JsonResponse({
            'success': True,
            'download_url': f"/download/{export.file_path}",
            'file_size': export.file_size,
            'expires_at': export.expires_at.isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'PDF_GENERATION_ERROR',
                'message': 'Failed to generate PDF'
            }
        }, status=400)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_export_word(request):
    """Generate Word export."""
    try:
        data = json.loads(request.body)
        resume_id = data.get('resume_id')
        options = data.get('options', {})
        
        resume = get_object_or_404(Resume, id=resume_id, user=request.user)
        
        # Generate Word document using export service
        export_service = ExportService()
        export = export_service.generate_word(resume, options, request.user)
        
        return JsonResponse({
            'success': True,
            'download_url': f"/download/{export.file_path}",
            'file_size': export.file_size,
            'expires_at': export.expires_at.isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error generating Word document: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': {
                'code': 'WORD_GENERATION_ERROR',
                'message': 'Failed to generate Word document'
            }
        }, status=400)


@login_required
def download_file(request, file_path):
    """Download exported files."""
    try:
        # Check if export exists and is not expired
        export = get_object_or_404(Export, file_path=file_path, user=request.user)
        
        if export.is_expired:
            raise Http404("Download link has expired")
        
        # Increment download count
        export.download_count += 1
        export.save()
        
        # Serve the file
        import os
        from django.conf import settings
        
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        if not os.path.exists(full_path):
            raise Http404("File not found")
        
        with open(full_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{os.path.basename(full_path)}"'
            return response
    
    except Http404:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        raise Http404("File not found")