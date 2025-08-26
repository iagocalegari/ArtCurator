import os
from PIL import Image
from app import db
from models import Artwork
from sqlalchemy import func

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def resize_image(filepath, max_size=(1200, 1200)):
    """Resize image to fit within max_size while maintaining aspect ratio"""
    try:
        with Image.open(filepath) as img:
            # Convert to RGB if necessary (for PNG with transparency)
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # Resize maintaining aspect ratio
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save with optimization
            img.save(filepath, 'JPEG', quality=85, optimize=True)
    except Exception as e:
        print(f"Error resizing image {filepath}: {e}")

def get_stats():
    """Get collection statistics"""
    total_artworks = Artwork.query.count()
    total_value = db.session.query(func.sum(Artwork.estimated_value)).scalar() or 0
    
    # Count unique artists
    unique_artists = db.session.query(func.count(func.distinct(Artwork.artist))).scalar()
    
    # Count by medium
    medium_counts = db.session.query(
        Artwork.medium, 
        func.count(Artwork.id).label('count')
    ).filter(Artwork.medium.isnot(None)).group_by(Artwork.medium).all()
    
    # Count by period
    period_counts = db.session.query(
        Artwork.period, 
        func.count(Artwork.id).label('count')
    ).filter(Artwork.period.isnot(None)).group_by(Artwork.period).all()
    
    # Count by condition
    condition_counts = db.session.query(
        Artwork.condition, 
        func.count(Artwork.id).label('count')
    ).filter(Artwork.condition.isnot(None)).group_by(Artwork.condition).all()
    
    return {
        'total_artworks': total_artworks,
        'total_value': total_value,
        'unique_artists': unique_artists,
        'medium_counts': dict(medium_counts),
        'period_counts': dict(period_counts),
        'condition_counts': dict(condition_counts)
    }

def format_currency(value):
    """Format currency for display"""
    if value is None:
        return "Not specified"
    return f"${value:,.2f}"

def format_date(date):
    """Format date for display"""
    if date is None:
        return "Not specified"
    return date.strftime("%B %d, %Y")

# Register template filters
from app import app

@app.template_filter('currency')
def currency_filter(value):
    return format_currency(value)

@app.template_filter('date_format')
def date_format_filter(date):
    return format_date(date)
