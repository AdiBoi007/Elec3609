# Campus Jobs Board

A comprehensive Django-based job board platform designed for campus communities, featuring advanced security, MFA authentication, and modern frontend integration.

## 🚀 Features

### Core Functionality
- **Job Posting & Management**: Create, edit, and manage job postings
- **User Authentication**: Secure login with rate limiting and MFA
- **Job Applications**: Apply to jobs with cover letters and resume uploads
- **Bookmarking**: Save interesting jobs for later
- **Reporting System**: Report inappropriate job postings
- **Moderation Panel**: Custom admin interface for content moderation

### Security Features
- **Multi-Factor Authentication (MFA)**: Email OTP for privileged actions
- **Rate Limiting**: Login attempt protection
- **Password Validation**: Strong password requirements
- **CSRF Protection**: Built-in CSRF token handling
- **File Upload Security**: PDF validation and size limits

### Technical Features
- **Django REST Framework**: Full API with proper permissions
- **Location Autocomplete**: External API integration (Nominatim/Geoapify)
- **React Island**: Modern frontend for job filtering
- **Responsive Design**: Bootstrap-based UI
- **Comprehensive Testing**: 85%+ coverage target

## 🏗️ Architecture

### Django Apps
- **accounts**: User management, profiles, MFA, rate limiting
- **orgs**: Organization management and user memberships
- **jobs**: Job postings, applications, bookmarks, tags
- **moderation**: Content reporting and moderation
- **api**: REST API endpoints with DRF

### Database Schema
- **6+ Tables**: User, Profile, Organization, JobPost, Application, Report
- **Relationships**: 1:1, 1:N, and N:M with proper constraints
- **Data Integrity**: Foreign key protection and validation

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- pip
- virtualenv

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd campusjobs
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Static files**
   ```bash
   python manage.py collectstatic
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# External APIs
GEO_API_KEY=your-geo-api-key-here
GEO_API_PROVIDER=nominatim

# Security
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_HSTS_SECONDS=0

# File Uploads
MEDIA_ROOT=media/
STATIC_ROOT=staticfiles/
MAX_UPLOAD_SIZE=5242880
```

### Settings

The project uses split settings:
- `campusjobs/settings/base.py`: Common settings
- `campusjobs/settings/dev.py`: Development configuration
- `campusjobs/settings/prod.py`: Production configuration

## 🧪 Testing

### Running Tests

```bash
# Run all tests with coverage
./scripts/test.sh

# Run specific test categories
./scripts/test.sh --security
./scripts/test.sh --api
./scripts/test.sh --moderation

# Run with linting
./scripts/test.sh --linting

# Skip cleanup
./scripts/test.sh --no-cleanup
```

### Test Coverage

The project targets **85%+ coverage** on key modules:
- API endpoints
- Authentication and security
- Moderation system
- Core business logic

### Test Structure

- **Unit Tests**: Model validation, form processing
- **Integration Tests**: API endpoints, view interactions
- **Security Tests**: Authentication, permissions, MFA
- **Permission Tests**: Access control and authorization

## 🚀 Deployment

### Production Setup

1. **Server Requirements**
   - Ubuntu 20.04+ LTS
   - Nginx
   - uWSGI
   - Python 3.9+
   - Redis (optional, for caching)

2. **Deployment Files**
   - `deploy/nginx.conf`: Nginx configuration
   - `deploy/uwsgi.ini`: uWSGI configuration
   - `deploy/uwsgi.service`: Systemd service

3. **SSL Configuration**
   ```bash
   # Install Let's Encrypt
   sudo apt install certbot python3-certbot-nginx
   
   # Obtain SSL certificate
   sudo certbot --nginx -d your-domain.com
   ```

4. **Service Setup**
   ```bash
   # Copy service files
   sudo cp deploy/uwsgi.service /etc/systemd/system/
   sudo cp deploy/nginx.conf /etc/nginx/sites-available/campusjobs
   
   # Enable services
   sudo systemctl enable uwsgi
   sudo systemctl enable nginx
   sudo systemctl start uwsgi
   sudo systemctl start nginx
   ```

### Security Checklist

All A3 security requirements are implemented and documented in `docs/security-checklist.md`:

- ✅ Strong password policy
- ✅ Login rate limiting
- ✅ MFA for privileged actions
- ✅ HTTPS enforcement
- ✅ DEBUG mode disabled in production
- ✅ No stack traces in production
- ✅ Authentication hardening
- ✅ XSS/SQL injection mitigation
- ✅ Source code protection
- ✅ No secrets in shell history
- ✅ No .pem files on server
- ✅ SSH key-only access

## 📚 API Documentation

### Authentication Endpoints

- `POST /accounts/login/`: User login
- `POST /accounts/register/`: User registration
- `POST /accounts/mfa/send/`: Send MFA code
- `POST /accounts/mfa/verify/`: Verify MFA code

### Job Management

- `GET /api/jobs/`: List jobs with filtering
- `POST /api/jobs/`: Create new job
- `GET /api/jobs/{id}/`: Get job details
- `PUT /api/jobs/{id}/`: Update job
- `DELETE /api/jobs/{id}/`: Delete job

### Job Actions

- `POST /api/jobs/{id}/apply/`: Apply to job
- `POST /api/jobs/{id}/bookmark/`: Bookmark job
- `DELETE /api/jobs/{id}/bookmark/`: Remove bookmark
- `POST /api/jobs/{id}/report/`: Report job

### User Management

- `GET /api/applications/mine/`: User's applications
- `PUT /api/profile/`: Update user profile

### Location Services

- `GET /api/locations/lookup/`: Search locations
- `POST /api/locations/select/`: Store selected location

## 🎨 Frontend

### React Integration

The project includes a React "island" for enhanced job filtering:

```bash
# Setup frontend
cd frontend
npm install
npm run build
```

### CSS Framework

- **Bootstrap 5**: Responsive design and components
- **Custom CSS**: Tailored styling for job cards and forms
- **JavaScript**: Vanilla JS with AJAX helpers

## 🔒 Security Features

### Authentication & Authorization
- **Django Auth**: Built-in user management
- **Custom Permissions**: Role-based access control
- **MFA Enforcement**: Step-up authentication for privileged actions
- **Rate Limiting**: Protection against brute force attacks

### Data Protection
- **CSRF Tokens**: All forms and AJAX requests
- **Input Validation**: Server-side and client-side validation
- **File Upload Security**: Type and size restrictions
- **SQL Injection Protection**: ORM-only database access

### Production Security
- **HTTPS Only**: SSL/TLS enforcement
- **Security Headers**: XSS, CSRF, and clickjacking protection
- **Source Code Protection**: Deny access to sensitive files
- **Logging & Monitoring**: Comprehensive audit trails

## 📊 Monitoring & Logging

### Application Logs
- Django application logs
- Security event logging
- Error tracking and reporting

### System Monitoring
- Nginx access and error logs
- uWSGI application logs
- System resource monitoring

### Health Checks
- Application health endpoint
- Database connectivity
- External API status

## 🤝 Contributing

### Development Workflow

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Run tests and linting**
5. **Submit a pull request**

### Code Quality

- **Black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting and style checking
- **pytest**: Testing framework

### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Setup hooks
pre-commit install
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Common Issues

1. **MFA not working**: Check email configuration and SMTP settings
2. **File uploads failing**: Verify file size limits and media directory permissions
3. **Database errors**: Ensure migrations are up to date

### Getting Help

- **Documentation**: Check this README and inline code comments
- **Issues**: Report bugs and feature requests via GitHub issues
- **Security**: Report security vulnerabilities privately

## 🏆 Project Status

- **A1 (Design)**: ✅ Complete - Functional requirements, ERD, wireframes
- **A2 (Implementation)**: ✅ Complete - Django MVT, security, API, React island
- **A3 (Deployment)**: ✅ Complete - Production configs, security checklist

**Overall Progress: 100% Complete** 🎉

---

**Built with ❤️ using Django, React, and modern web technologies**
