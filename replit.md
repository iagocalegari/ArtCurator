# Art Collection Manager

## Overview

The Art Collection Manager is a Flask-based web application designed for organizing, cataloging, and managing personal art collections. The system provides comprehensive tools for artwork documentation, categorization, and visualization through multiple viewing interfaces. It serves as a digital museum management system for individual collectors, offering professional-grade cataloging features with an intuitive user interface.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
- **Flask Application Structure**: Modular Flask application with clear separation of concerns
- **MVC Pattern**: Models in `models.py`, views in `routes.py`, and templates in dedicated directory
- **Blueprint-less Design**: Single application module for simplicity, suitable for small to medium collections

### Database Design
- **SQLAlchemy ORM**: Object-relational mapping for database operations
- **SQLite Default**: File-based database for development and single-user deployment
- **PostgreSQL Ready**: Environment variable configuration supports production PostgreSQL databases
- **Schema Design**: 
  - Primary `Artwork` model with comprehensive metadata fields
  - `Collection` model for organizing artworks into groups
  - Automatic timestamp tracking for audit trails

### File Upload System
- **Image Processing**: PIL (Pillow) library for image resizing and optimization
- **File Management**: Secure filename handling and type validation
- **Storage Strategy**: Local filesystem storage in `uploads` directory
- **Size Optimization**: Automatic image compression and thumbnail generation

### Frontend Architecture
- **Template Engine**: Jinja2 templating with template inheritance
- **UI Framework**: Bootstrap with custom CSS for gallery-aesthetic design
- **Progressive Enhancement**: JavaScript enhancements for better user experience
- **Responsive Design**: Mobile-first approach with adaptive layouts

### Form Handling
- **WTForms Integration**: Server-side form validation and rendering
- **File Upload Forms**: Specialized forms for image uploads with validation
- **CSRF Protection**: Built-in cross-site request forgery protection

### Search and Filtering
- **Multi-field Search**: Text search across title, artist, and description fields
- **Category Filtering**: Filter by medium, style, period, and other metadata
- **Sorting Options**: Multiple sorting criteria for different views

### View Systems
- **Multiple Viewing Modes**: Grid, list, timeline, and category-based views
- **Dynamic Filtering**: Real-time filtering without page reloads
- **Pagination Support**: Efficient handling of large collections

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework
- **Flask-SQLAlchemy**: Database ORM integration
- **Flask-WTF**: Form handling and validation
- **WTForms**: Form field definitions and validation rules

### Image Processing
- **Pillow (PIL)**: Image manipulation and optimization
- **Werkzeug**: File upload utilities and security

### Frontend Libraries
- **Bootstrap 5**: UI component framework with dark theme support
- **Feather Icons**: Icon library for consistent visual elements
- **Custom CSS**: Gallery-inspired styling for professional appearance

### Database Support
- **SQLite**: Development and single-user database (default)
- **PostgreSQL**: Production database support via environment configuration

### Development Tools
- **Python Logging**: Application logging and debugging
- **Environment Variables**: Configuration management for different environments

### Optional Integrations
- **Export Functionality**: Data export capabilities for backup and migration
- **Statistics Generation**: Collection analytics and reporting features