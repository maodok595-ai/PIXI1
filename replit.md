# Overview

This is a Flask web application that provides a PDF generation service integrated with PayDunya payment processing. Users can input text through a web form, pay a fee of 50 F CFA via PayDunya's mobile money platform, and receive a generated PDF document containing their text. The application is designed for deployment on Render with production-ready configuration.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Flask**: Lightweight Python web framework chosen for its simplicity and rapid development capabilities
- **Route Structure**: Simple route-based architecture with payment initiation and PDF generation endpoints
- **Session Management**: Flask sessions used to store user text between payment and PDF generation steps

## Payment Processing
- **PayDunya Integration**: Third-party payment service for mobile money transactions in West Africa
- **API Authentication**: Multi-key authentication system using master, private, public keys and token
- **Payment Flow**: Two-step process - invoice creation followed by payment confirmation

## PDF Generation
- **FPDF Library**: Python library for PDF creation, chosen for its lightweight nature and sufficient features for text-to-PDF conversion
- **Temporary File Handling**: Uses Python's tempfile module for secure temporary PDF storage before download

## Frontend Architecture
- **Template Engine**: Jinja2 templating (Flask default) for dynamic HTML rendering
- **Single Page Design**: Minimal interface with form submission and error handling
- **Responsive Layout**: CSS styling for mobile and desktop compatibility

## Configuration Management
- **Environment Variables**: All sensitive configuration (API keys, secret keys) stored as environment variables
- **Production Ready**: Separate development and production configurations with debug mode controls

## Error Handling
- **Input Validation**: Server-side validation for text input and payment verification
- **Graceful Degradation**: User-friendly error messages for payment failures and configuration issues

# External Dependencies

## Payment Service
- **PayDunya API**: Mobile money payment processor for West African markets
  - Endpoints: Invoice creation and payment confirmation
  - Authentication: Multi-key system with master, private, public keys and token
  - Supported currencies: West African CFA franc

## Python Libraries
- **Flask 3.0.0**: Core web framework
- **requests 2.31.0**: HTTP client for PayDunya API communication
- **fpdf2 2.7.6**: PDF generation library
- **gunicorn 21.2.0**: WSGI HTTP server for production deployment

## Deployment Platform
- **Render**: Cloud platform for web service hosting
- **Gunicorn**: Production WSGI server configuration
- **Environment Variables**: Platform-managed configuration for API keys and application settings

## Runtime Environment
- **Python 3.x**: Application runtime
- **pip**: Dependency management through requirements.txt