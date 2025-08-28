"""
Forms for jobs app.
"""
from django import forms
from .models import JobPost, Application, Tag, Location
from orgs.models import Organization


class JobPostForm(forms.ModelForm):
    """Form for creating/editing job posts."""
    
    class Meta:
        model = JobPost
        fields = ['organization', 'title', 'description', 'employment_type', 'location', 'tags']
        widgets = {
            'organization': forms.Select(attrs={
                'class': 'form-select',
                'required': True
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter job title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Enter job description'
            }),
            'employment_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'location': forms.Select(attrs={
                'class': 'form-select',
                'required': False
            }),
            'tags': forms.SelectMultiple(attrs={
                'class': 'form-select',
                'size': 5
            }),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter organizations based on user membership
        if user and not user.is_superuser:
            user_orgs = Organization.objects.filter(
                user_memberships__user=user
            ).distinct()
            self.fields['organization'].queryset = user_orgs
        else:
            self.fields['organization'].queryset = Organization.objects.all()
        
        # Make tags optional
        self.fields['tags'].required = False
        self.fields['location'].required = False
    
    def clean_title(self):
        """Validate job title."""
        title = self.cleaned_data.get('title')
        if not title or len(title.strip()) < 5:
            raise forms.ValidationError('Job title must be at least 5 characters long.')
        return title.strip()
    
    def clean_description(self):
        """Validate job description."""
        description = self.cleaned_data.get('description')
        if not description or len(description.strip()) < 20:
            raise forms.ValidationError('Job description must be at least 20 characters long.')
        return description.strip()


class ApplicationForm(forms.ModelForm):
    """Form for job applications."""
    
    class Meta:
        model = Application
        fields = ['cover_letter', 'resume_url']
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Write your cover letter here...'
            }),
            'resume_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com/resume.pdf'
            }),
        }
    
    def clean_cover_letter(self):
        """Validate cover letter."""
        cover_letter = self.cleaned_data.get('cover_letter')
        if not cover_letter or len(cover_letter.strip()) < 50:
            raise forms.ValidationError('Cover letter must be at least 50 characters long.')
        return cover_letter.strip()
    
    def clean_resume_url(self):
        """Validate resume URL."""
        resume_url = self.cleaned_data.get('resume_url')
        if not resume_url:
            raise forms.ValidationError('Resume URL is required.')
        if not resume_url.startswith(('http://', 'https://')):
            raise forms.ValidationError('Please enter a valid URL starting with http:// or https://')
        return resume_url


class JobSearchForm(forms.Form):
    """Form for job search and filtering."""
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search jobs...'
        })
    )
    
    tag = forms.ModelChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        empty_label="All Tags",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    org = forms.ModelChoiceField(
        queryset=Organization.objects.all(),
        required=False,
        empty_label="All Organizations",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    job_type = forms.ChoiceField(
        choices=[('', 'All Types')] + JobPost.EMPLOYMENT_TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    location = forms.ModelChoiceField(
        queryset=Location.objects.all(),
        required=False,
        empty_label="All Locations",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
