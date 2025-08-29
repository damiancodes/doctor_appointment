from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Doctor, Patient
from .security import SecurityUtils

class EnhancedUserCreationForm(UserCreationForm):
    """Enhanced user creation form with better validation and security"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email'
        })
    )
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
            'autocomplete': 'given-name'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
            'autocomplete': 'family-name'
        })
    )
    
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a unique username',
            'autocomplete': 'username'
        })
    )
    
    password1 = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'autocomplete': 'new-password'
        }),
        help_text=_("Password must be at least 8 characters long and contain uppercase, lowercase, numbers, and special characters.")
    )
    
    password2 = forms.CharField(
        label=_("Confirm Password"),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'autocomplete': 'new-password'
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = SecurityUtils.validate_email_format(email)
            
            # Check if email already exists
            if User.objects.filter(email=email).exists():
                raise ValidationError(_('A user with this email address already exists.'))
        
        return email
    
    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if password:
            SecurityUtils.validate_strong_password(password)
        return password
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username:
            # Check for common usernames that might be security risks
            common_usernames = ['admin', 'root', 'test', 'guest', 'user']
            if username.lower() in common_usernames:
                raise ValidationError(_('This username is not allowed for security reasons.'))
            
            # Check if username already exists
            if User.objects.filter(username=username).exists():
                raise ValidationError(_('A user with this username already exists.'))
        
        return username

class EnhancedDoctorForm(forms.ModelForm):
    """Enhanced doctor form with better validation"""
    
    address = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your complete address',
            'autocomplete': 'street-address'
        })
    )
    
    mobile = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your mobile number',
            'autocomplete': 'tel'
        })
    )
    
    department = forms.ChoiceField(
        choices=Doctor.departments,
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    profile_pic = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        help_text=_("Upload a professional profile picture (JPG, PNG, GIF up to 5MB)")
    )
    
    class Meta:
        model = Doctor
        fields = ('address', 'mobile', 'department', 'profile_pic')
    
    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if mobile:
            mobile = SecurityUtils.validate_mobile_number(mobile)
        return mobile
    
    def clean_address(self):
        address = self.cleaned_data.get('address')
        if address:
            address = SecurityUtils.sanitize_input(address)
        return address

class EnhancedPatientForm(forms.ModelForm):
    """Enhanced patient form with better validation"""
    
    address = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your complete address',
            'autocomplete': 'street-address'
        })
    )
    
    mobile = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your mobile number',
            'autocomplete': 'tel'
        })
    )
    
    symptoms = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Describe your symptoms in detail',
            'autocomplete': 'off'
        }),
        help_text=_("Please provide a detailed description of your symptoms")
    )
    
    profile_pic = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        }),
        help_text=_("Upload a profile picture (JPG, PNG, GIF up to 5MB)")
    )
    
    class Meta:
        model = Patient
        fields = ('address', 'mobile', 'symptoms', 'profile_pic')
    
    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if mobile:
            mobile = SecurityUtils.validate_mobile_number(mobile)
        return mobile
    
    def clean_symptoms(self):
        symptoms = self.cleaned_data.get('symptoms')
        if symptoms:
            symptoms = SecurityUtils.sanitize_input(symptoms)
        return symptoms
    
    def clean_address(self):
        address = self.cleaned_data.get('address')
        if address:
            address = SecurityUtils.sanitize_input(address)
        return address

class EnhancedAppointmentForm(forms.Form):
    """Enhanced appointment booking form"""
    
    appointment_date = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'min': 'today'
        }),
        help_text=_("Select a date for your appointment")
    )
    
    appointment_time = forms.ChoiceField(
        choices=[
            ('09:00', '9:00 AM'),
            ('10:00', '10:00 AM'),
            ('11:00', '11:00 AM'),
            ('12:00', '12:00 PM'),
            ('14:00', '2:00 PM'),
            ('15:00', '3:00 PM'),
            ('16:00', '4:00 PM'),
            ('17:00', '5:00 PM'),
        ],
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    description = forms.CharField(
        max_length=500,
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Describe the reason for your appointment and any specific concerns'
        }),
        help_text=_("Please provide details about your appointment reason")
    )
    
    preferred_doctor = forms.ModelChoiceField(
        queryset=Doctor.objects.filter(status=True),
        required=False,
        empty_label="Any available doctor",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    emergency_contact = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Emergency contact number (optional)',
            'autocomplete': 'tel'
        })
    )
    
    def clean_appointment_date(self):
        date = self.cleaned_data.get('appointment_date')
        if date:
            # Check if date is not in the past
            from datetime import date as date_today
            if date < date_today.today():
                raise ValidationError(_('Appointment date cannot be in the past.'))
            
            # Check if date is not too far in the future (3 months)
            from datetime import timedelta
            max_date = date_today.today() + timedelta(days=90)
            if date > max_date:
                raise ValidationError(_('Appointment date cannot be more than 3 months in the future.'))
        
        return date
    
    def clean_description(self):
        description = self.cleaned_data.get('description')
        if description:
            description = SecurityUtils.sanitize_input(description)
        return description

class EnhancedLoginForm(forms.Form):
    """Enhanced login form with security features"""
    
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username or email',
            'autocomplete': 'username'
        })
    )
    
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password'
        })
    )
    
    remember_me = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username:
            username = SecurityUtils.sanitize_input(username)
        return username

class PasswordResetForm(forms.Form):
    """Enhanced password reset form"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your registered email address',
            'autocomplete': 'email'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = SecurityUtils.validate_email_format(email)
        return email

class ProfileUpdateForm(forms.Form):
    """Enhanced profile update form"""
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'given-name'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'family-name'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'autocomplete': 'email'
        })
    )
    
    mobile = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'tel'
        })
    )
    
    address = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'street-address'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = SecurityUtils.validate_email_format(email)
        return email
    
    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if mobile:
            mobile = SecurityUtils.validate_mobile_number(mobile)
        return mobile
    
    def clean_address(self):
        address = self.cleaned_data.get('address')
        if address:
            address = SecurityUtils.sanitize_input(address)
        return address
