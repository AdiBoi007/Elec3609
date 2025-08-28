"""
Forms for accounts app.
"""
from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    """Form for editing user profile."""
    
    class Meta:
        model = Profile
        fields = ['display_name', 'program', 'year', 'resume_url']
        widgets = {
           'display_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your display name'
            }),
            'program': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Computer Science, Engineering'
            }),
            'year': forms.Select(attrs={
                'class': 'form-select'
            }, choices=[
                (1, '1st Year'),
                (2, '2nd Year'),
                (3, '3rd Year'),
                (4, '4th Year'),
                (5, '5th Year'),
                (6, '6th Year'),
                (7, '7th Year'),
                (8, '8th Year'),
                (9, '9th Year'),
                (10, '10th Year'),
            ]),
            'resume_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/resume.pdf'
            }),
        }
    
    def clean_display_name(self):
        """Validate display name."""
        display_name = self.cleaned_data.get('display_name')
        if not display_name or len(display_name.strip()) < 2:
            raise forms.ValidationError('Display name must be at least 2 characters long.')
        return display_name.strip()
    
    def clean_program(self):
        """Validate program."""
        program = self.cleaned_data.get('program')
        if not program or len(program.strip()) < 2:
            raise forms.ValidationError('Program must be at least 2 characters long.')
        return program.strip()
    
    def clean_resume_url(self):
        """Validate resume URL."""
        resume_url = self.cleaned_data.get('resume_url')
        if resume_url:
            if not resume_url.startswith(('http://', 'https://')):
                raise forms.ValidationError('Please enter a valid URL starting with http:// or https://')
        return resume_url
