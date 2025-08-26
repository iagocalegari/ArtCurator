import os
from flask import render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
from app import app, db
from models import Artwork, Collection
from forms import ArtworkForm, SearchForm
from utils import allowed_file, get_stats, resize_image
from sqlalchemy import or_, and_, desc, asc
from datetime import datetime

@app.route('/')
def index():
    """Homepage with recent artworks and quick stats"""
    recent_artworks = Artwork.query.order_by(desc(Artwork.created_at)).limit(6).all()
    stats = get_stats()
    return render_template('index.html', recent_artworks=recent_artworks, stats=stats)

@app.route('/dashboard')
def dashboard():
    """Collection dashboard with comprehensive statistics"""
    stats = get_stats()
    
    # Get recent artworks
    recent_artworks = Artwork.query.order_by(desc(Artwork.created_at)).limit(10).all()
    
    # Get top artists by number of works
    from sqlalchemy import func
    top_artists = db.session.query(
        Artwork.artist, 
        func.count(Artwork.id).label('count')
    ).group_by(Artwork.artist).order_by(desc('count')).limit(5).all()
    
    # Get artworks by medium
    medium_stats = db.session.query(
        Artwork.medium, 
        func.count(Artwork.id).label('count')
    ).filter(Artwork.medium.isnot(None)).group_by(Artwork.medium).all()
    
    # Get artworks by period
    period_stats = db.session.query(
        Artwork.period, 
        func.count(Artwork.id).label('count')
    ).filter(Artwork.period.isnot(None)).group_by(Artwork.period).all()
    
    return render_template('dashboard.html', 
                         stats=stats, 
                         recent_artworks=recent_artworks,
                         top_artists=top_artists,
                         medium_stats=medium_stats,
                         period_stats=period_stats)

@app.route('/add-artwork', methods=['GET', 'POST'])
def add_artwork():
    """Add new artwork to collection"""
    form = ArtworkForm()
    
    if form.validate_on_submit():
        artwork = Artwork(
            title=form.title.data,
            artist=form.artist.data,
            year_created=form.year_created.data,
            medium=form.medium.data,
            style=form.style.data,
            period=form.period.data,
            dimensions=form.dimensions.data,
            size_category=form.size_category.data,
            estimated_value=form.estimated_value.data,
            description=form.description.data,
            location=form.location.data,
            condition=form.condition.data,
            acquisition_date=form.acquisition_date.data,
            acquisition_method=form.acquisition_method.data,
            provenance=form.provenance.data,
            tags=form.tags.data
        )
        
        # Handle image upload
        if form.image.data:
            file = form.image.data
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to filename to avoid conflicts
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                
                # Save and resize image
                file.save(filepath)
                resize_image(filepath, max_size=(1200, 1200))
                artwork.image_filename = filename
        
        db.session.add(artwork)
        db.session.commit()
        flash(f'Artwork "{artwork.title}" has been added to your collection!', 'success')
        return redirect(url_for('artwork_detail', id=artwork.id))
    
    return render_template('add_artwork.html', form=form)

@app.route('/artwork/<int:id>')
def artwork_detail(id):
    """Display detailed view of a single artwork"""
    artwork = Artwork.query.get_or_404(id)
    return render_template('artwork_detail.html', artwork=artwork)

@app.route('/artwork/<int:id>/edit', methods=['GET', 'POST'])
def edit_artwork(id):
    """Edit existing artwork"""
    artwork = Artwork.query.get_or_404(id)
    form = ArtworkForm(obj=artwork)
    
    if form.validate_on_submit():
        form.populate_obj(artwork)
        
        # Handle image upload
        if form.image.data:
            file = form.image.data
            if allowed_file(file.filename):
                # Delete old image if exists
                if artwork.image_filename:
                    old_path = os.path.join(app.config['UPLOAD_FOLDER'], artwork.image_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                
                file.save(filepath)
                resize_image(filepath, max_size=(1200, 1200))
                artwork.image_filename = filename
        
        artwork.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Artwork "{artwork.title}" has been updated!', 'success')
        return redirect(url_for('artwork_detail', id=artwork.id))
    
    return render_template('edit_artwork.html', form=form, artwork=artwork)

@app.route('/artwork/<int:id>/delete', methods=['POST'])
def delete_artwork(id):
    """Delete artwork from collection"""
    artwork = Artwork.query.get_or_404(id)
    
    # Delete image file if exists
    if artwork.image_filename:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], artwork.image_filename)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    title = artwork.title
    db.session.delete(artwork)
    db.session.commit()
    flash(f'Artwork "{title}" has been deleted from your collection.', 'info')
    return redirect(url_for('grid_view'))

@app.route('/collection/grid')
def grid_view():
    """Grid view of artworks with search and filter"""
    form = SearchForm()
    query = Artwork.query
    
    # Apply search filters
    if request.args.get('search_query'):
        search_term = request.args.get('search_query')
        query = query.filter(or_(
            Artwork.title.contains(search_term),
            Artwork.artist.contains(search_term),
            Artwork.description.contains(search_term),
            Artwork.tags.contains(search_term)
        ))
    
    # Apply category filters
    for field in ['artist_filter', 'medium_filter', 'style_filter', 'period_filter', 'size_filter', 'condition_filter']:
        value = request.args.get(field)
        if value:
            column = getattr(Artwork, field.replace('_filter', ''))
            if field == 'artist_filter':
                query = query.filter(column.contains(value))
            else:
                query = query.filter(column == value)
    
    # Apply sorting
    sort_by = request.args.get('sort_by', 'title')
    sort_order = request.args.get('sort_order', 'asc')
    
    if hasattr(Artwork, sort_by):
        column = getattr(Artwork, sort_by)
        if sort_order == 'desc':
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))
    
    artworks = query.all()
    return render_template('grid_view.html', artworks=artworks, form=form)

@app.route('/collection/list')
def list_view():
    """List view of artworks with detailed information"""
    form = SearchForm()
    query = Artwork.query
    
    # Apply same filtering logic as grid view
    if request.args.get('search_query'):
        search_term = request.args.get('search_query')
        query = query.filter(or_(
            Artwork.title.contains(search_term),
            Artwork.artist.contains(search_term),
            Artwork.description.contains(search_term),
            Artwork.tags.contains(search_term)
        ))
    
    for field in ['artist_filter', 'medium_filter', 'style_filter', 'period_filter', 'size_filter', 'condition_filter']:
        value = request.args.get(field)
        if value:
            column = getattr(Artwork, field.replace('_filter', ''))
            if field == 'artist_filter':
                query = query.filter(column.contains(value))
            else:
                query = query.filter(column == value)
    
    sort_by = request.args.get('sort_by', 'title')
    sort_order = request.args.get('sort_order', 'asc')
    
    if hasattr(Artwork, sort_by):
        column = getattr(Artwork, sort_by)
        if sort_order == 'desc':
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))
    
    artworks = query.all()
    return render_template('list_view.html', artworks=artworks, form=form)

@app.route('/collection/timeline')
def timeline_view():
    """Timeline view organized by year created"""
    artworks = Artwork.query.filter(Artwork.year_created.isnot(None)).order_by(asc(Artwork.year_created)).all()
    
    # Group artworks by decade for better visualization
    timeline_data = {}
    for artwork in artworks:
        decade = (artwork.year_created // 10) * 10
        decade_key = f"{decade}s"
        if decade_key not in timeline_data:
            timeline_data[decade_key] = []
        timeline_data[decade_key].append(artwork)
    
    return render_template('timeline_view.html', timeline_data=timeline_data)

@app.route('/collection/categories')
def category_view():
    """Category-based view with tabs for different categorizations"""
    # Get all unique values for each category
    artists = db.session.query(Artwork.artist).distinct().filter(Artwork.artist.isnot(None)).all()
    mediums = db.session.query(Artwork.medium).distinct().filter(Artwork.medium.isnot(None)).all()
    styles = db.session.query(Artwork.style).distinct().filter(Artwork.style.isnot(None)).all()
    periods = db.session.query(Artwork.period).distinct().filter(Artwork.period.isnot(None)).all()
    
    # Get artworks grouped by category
    category = request.args.get('category', 'artist')
    
    if category == 'artist':
        grouped_artworks = {}
        for artist in artists:
            artist_name = artist[0]
            artworks = Artwork.query.filter_by(artist=artist_name).all()
            grouped_artworks[artist_name] = artworks
    elif category == 'medium':
        grouped_artworks = {}
        for medium in mediums:
            medium_name = medium[0]
            artworks = Artwork.query.filter_by(medium=medium_name).all()
            grouped_artworks[medium_name] = artworks
    elif category == 'style':
        grouped_artworks = {}
        for style in styles:
            style_name = style[0]
            artworks = Artwork.query.filter_by(style=style_name).all()
            grouped_artworks[style_name] = artworks
    elif category == 'period':
        grouped_artworks = {}
        for period in periods:
            period_name = period[0]
            artworks = Artwork.query.filter_by(period=period_name).all()
            grouped_artworks[period_name] = artworks
    else:
        grouped_artworks = {}
    
    return render_template('category_view.html', 
                         grouped_artworks=grouped_artworks,
                         current_category=category,
                         artists=[a[0] for a in artists],
                         mediums=[m[0] for m in mediums],
                         styles=[s[0] for s in styles],
                         periods=[p[0] for p in periods])

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded images"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/export')
def export_collection():
    """Export collection data as JSON"""
    artworks = Artwork.query.all()
    
    export_data = []
    for artwork in artworks:
        artwork_data = {
            'title': artwork.title,
            'artist': artwork.artist,
            'year_created': artwork.year_created,
            'medium': artwork.medium,
            'style': artwork.style,
            'period': artwork.period,
            'dimensions': artwork.dimensions,
            'size_category': artwork.size_category,
            'estimated_value': artwork.estimated_value,
            'description': artwork.description,
            'location': artwork.location,
            'condition': artwork.condition,
            'acquisition_date': artwork.acquisition_date.isoformat() if artwork.acquisition_date else None,
            'acquisition_method': artwork.acquisition_method,
            'provenance': artwork.provenance,
            'tags': artwork.tags,
            'created_at': artwork.created_at.isoformat(),
            'updated_at': artwork.updated_at.isoformat()
        }
        export_data.append(artwork_data)
    
    return jsonify({
        'collection_export': export_data,
        'export_date': datetime.now().isoformat(),
        'total_artworks': len(export_data)
    })
