"""
Django forms for resume_generator project.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Resume, Template


class CustomUserCreationForm(UserCreationForm):
    """
    Custom user registration form with additional fields.
    """
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


class ResumeForm(forms.ModelForm):
    """
    Form for creating and updating resumes.
    """
    class Meta:
        model = Resume
        fields = ['title', 'template', 'summary']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter resume title'}),
            'template': forms.Select(attrs={'class': 'form-control'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Brief professional summary'}),
        }


class TemplateForm(forms.ModelForm):
    """
    Form for creating and updating templates.
    """
    class Meta:
        model = Template
        fields = ['name', 'description', 'css_styles', 'html_structure', 'thumbnail', 'is_premium']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'css_styles': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'html_structure': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'thumbnail': forms.TextInput(attrs={'class': 'form-control'}),
        }