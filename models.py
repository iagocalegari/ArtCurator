from app import db
from datetime import datetime
from sqlalchemy import func

class Artwork(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    artist = db.Column(db.String(200), nullable=False)
    year_created = db.Column(db.Integer)
    medium = db.Column(db.String(100))
    style = db.Column(db.String(100))
    period = db.Column(db.String(100))
    dimensions = db.Column(db.String(100))  # e.g., "24x36 inches"
    size_category = db.Column(db.String(50))  # Small, Medium, Large
    estimated_value = db.Column(db.Float)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))  # Where it's stored/displayed
    condition = db.Column(db.String(100))  # Excellent, Good, Fair, Poor
    acquisition_date = db.Column(db.Date)
    acquisition_method = db.Column(db.String(100))  # Purchase, Gift, Commission, etc.
    provenance = db.Column(db.Text)  # History of ownership
    image_filename = db.Column(db.String(255))
    tags = db.Column(db.String(500))  # Comma-separated tags for additional categorization
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Artwork {self.title} by {self.artist}>'
    
    @property
    def tag_list(self):
        """Return tags as a list"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
    
    @tag_list.setter
    def tag_list(self, tags):
        """Set tags from a list"""
        if tags:
            self.tags = ', '.join(tags)
        else:
            self.tags = ''

class Collection(db.Model):
    """Model for organizing artworks into collections"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Many-to-many relationship with artworks
    artworks = db.relationship('Artwork', secondary='collection_artwork', backref='collections')

# Association table for many-to-many relationship
collection_artwork = db.Table('collection_artwork',
    db.Column('collection_id', db.Integer, db.ForeignKey('collection.id'), primary_key=True),
    db.Column('artwork_id', db.Integer, db.ForeignKey('artwork.id'), primary_key=True)
)
