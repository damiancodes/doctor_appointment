import re
import hashlib
import secrets
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from datetime import datetime, timedelta

class SecurityUtils:
    """Enhanced security utilities for the hospital management system"""
    
    @staticmethod
    def validate_strong_password(password):
        """
        Enhanced password validation with custom rules
        """
        # Check minimum length
        if len(password) < 8:
            raise ValidationError(_('Password must be at least 8 characters long.'))
        
        # Check for uppercase letters
        if not re.search(r'[A-Z]', password):
            raise ValidationError(_('Password must contain at least one uppercase letter.'))
        
        # Check for lowercase letters
        if not re.search(r'[a-z]', password):
            raise ValidationError(_('Password must contain at least one lowercase letter.'))
        
        # Check for numbers
        if not re.search(r'\d', password):
            raise ValidationError(_('Password must contain at least one number.'))
        
        # Check for special characters
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError(_('Password must contain at least one special character.'))
        
        # Check for common weak passwords
        weak_passwords = ['password', '123456', 'qwerty', 'admin', 'hospital']
        if password.lower() in weak_passwords:
            raise ValidationError(_('This password is too common. Please choose a stronger password.'))
        
        return True
    
    @staticmethod
    def generate_secure_token():
        """Generate a cryptographically secure token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def hash_sensitive_data(data):
        """Hash sensitive data for storage"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    @staticmethod
    def rate_limit_check(key, max_attempts=5, window_minutes=15):
        """
        Rate limiting for login attempts and other sensitive operations
        """
        cache_key = f"rate_limit_{key}"
        attempts = cache.get(cache_key, 0)
        
        if attempts >= max_attempts:
            return False
        
        cache.set(cache_key, attempts + 1, window_minutes * 60)
        return True
    
    @staticmethod
    def validate_mobile_number(mobile):
        """Validate mobile number format"""
        # Remove any non-digit characters
        mobile_clean = re.sub(r'\D', '', mobile)
        
        # Check if it's a valid mobile number (10-15 digits)
        if not re.match(r'^\d{10,15}$', mobile_clean):
            raise ValidationError(_('Please enter a valid mobile number.'))
        
        return mobile_clean
    
    @staticmethod
    def sanitize_input(text):
        """Basic input sanitization"""
        if not text:
            return text
        
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', 'script', 'javascript']
        sanitized = text
        
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, '')
        
        return sanitized.strip()
    
    @staticmethod
    def validate_email_format(email):
        """Enhanced email validation"""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            raise ValidationError(_('Please enter a valid email address.'))
        
        # Check for disposable email domains
        disposable_domains = ['10minutemail.com', 'tempmail.org', 'guerrillamail.com']
        domain = email.split('@')[1].lower()
        
        if domain in disposable_domains:
            raise ValidationError(_('Disposable email addresses are not allowed.'))
        
        return email.lower()

class SessionManager:
    """Enhanced session management"""
    
    @staticmethod
    def create_secure_session(request, user):
        """Create a secure session with additional security measures"""
        # Regenerate session ID to prevent session fixation
        request.session.cycle_key()
        
        # Set session timeout (8 hours)
        request.session.set_expiry(8 * 60 * 60)
        
        # Store user info in session
        request.session['user_id'] = user.id
        request.session['username'] = user.username
        request.session['last_activity'] = datetime.now().isoformat()
        
        # Set secure session flags
        request.session['secure'] = True
        
        return True
    
    @staticmethod
    def update_last_activity(request):
        """Update last activity timestamp"""
        if request.user.is_authenticated:
            request.session['last_activity'] = datetime.now().isoformat()
    
    @staticmethod
    def check_session_timeout(request, timeout_hours=8):
        """Check if session has timed out"""
        if not request.user.is_authenticated:
            return False
        
        last_activity = request.session.get('last_activity')
        if not last_activity:
            return False
        
        try:
            last_activity_dt = datetime.fromisoformat(last_activity)
            timeout_threshold = datetime.now() - timedelta(hours=timeout_hours)
            
            if last_activity_dt < timeout_threshold:
                return True  # Session timed out
        except (ValueError, TypeError):
            return True  # Invalid timestamp, consider timed out
        
        return False

class AuditLogger:
    """Security audit logging"""
    
    @staticmethod
    def log_login_attempt(request, username, success, ip_address=None):
        """Log login attempts for security monitoring"""
        if not ip_address:
            ip_address = request.META.get('REMOTE_ADDR', 'Unknown')
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'username': username,
            'ip_address': ip_address,
            'user_agent': request.META.get('HTTP_USER_AGENT', 'Unknown'),
            'success': success,
            'session_id': request.session.session_key
        }
        
        # In a production environment, this would be logged to a secure log file
        # or sent to a logging service
        print(f"LOGIN_ATTEMPT: {log_entry}")
    
    @staticmethod
    def log_sensitive_operation(request, operation, details):
        """Log sensitive operations for audit purposes"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': request.user.id if request.user.is_authenticated else None,
            'username': request.user.username if request.user.is_authenticated else 'Anonymous',
            'operation': operation,
            'details': details,
            'ip_address': request.META.get('REMOTE_ADDR', 'Unknown'),
            'session_id': request.session.session_key
        }
        
        print(f"SENSITIVE_OPERATION: {log_entry}")
