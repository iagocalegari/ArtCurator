from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, IntegerField, FloatField, SelectField, DateField
from wtforms.validators import DataRequired, Optional, NumberRange
from datetime import datetime

class ArtworkForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    artist = StringField('Artist', validators=[DataRequired()])
    year_created = IntegerField('Year Created', validators=[Optional(), NumberRange(min=1, max=datetime.now().year)])
    medium = SelectField('Medium', choices=[
        ('', 'Select Medium'),
        ('Oil on Canvas', 'Oil on Canvas'),
        ('Acrylic on Canvas', 'Acrylic on Canvas'),
        ('Watercolor', 'Watercolor'),
        ('Digital Art', 'Digital Art'),
        ('Photography', 'Photography'),
        ('Sculpture - Bronze', 'Sculpture - Bronze'),
        ('Sculpture - Marble', 'Sculpture - Marble'),
        ('Sculpture - Wood', 'Sculpture - Wood'),
        ('Mixed Media', 'Mixed Media'),
        ('Charcoal', 'Charcoal'),
        ('Pastel', 'Pastel'),
        ('Ink', 'Ink'),
        ('Other', 'Other')
    ])
    style = SelectField('Style', choices=[
        ('', 'Select Style'),
        ('Abstract', 'Abstract'),
        ('Realism', 'Realism'),
        ('Impressionism', 'Impressionism'),
        ('Expressionism', 'Expressionism'),
        ('Cubism', 'Cubism'),
        ('Surrealism', 'Surrealism'),
        ('Minimalism', 'Minimalism'),
        ('Pop Art', 'Pop Art'),
        ('Contemporary', 'Contemporary'),
        ('Classical', 'Classical'),
        ('Modern', 'Modern'),
        ('Other', 'Other')
    ])
    period = SelectField('Period', choices=[
        ('', 'Select Period'),
        ('Ancient', 'Ancient'),
        ('Medieval', 'Medieval'),
        ('Renaissance', 'Renaissance'),
        ('Baroque', 'Baroque'),
        ('Neoclassical', 'Neoclassical'),
        ('Romantic', 'Romantic'),
        ('19th Century', '19th Century'),
        ('Early 20th Century', 'Early 20th Century'),
        ('Mid 20th Century', 'Mid 20th Century'),
        ('Late 20th Century', 'Late 20th Century'),
        ('Contemporary', 'Contemporary'),
        ('21st Century', '21st Century')
    ])
    dimensions = StringField('Dimensions (e.g., 24x36 inches)')
    size_category = SelectField('Size Category', choices=[
        ('', 'Select Size'),
        ('Small', 'Small (under 18 inches)'),
        ('Medium', 'Medium (18-36 inches)'),
        ('Large', 'Large (36-60 inches)'),
        ('Extra Large', 'Extra Large (over 60 inches)')
    ])
    estimated_value = FloatField('Estimated Value ($)', validators=[Optional(), NumberRange(min=0)])
    description = TextAreaField('Description')
    location = StringField('Location/Storage')
    condition = SelectField('Condition', choices=[
        ('', 'Select Condition'),
        ('Excellent', 'Excellent'),
        ('Very Good', 'Very Good'),
        ('Good', 'Good'),
        ('Fair', 'Fair'),
        ('Poor', 'Poor'),
        ('Restoration Needed', 'Restoration Needed')
    ])
    acquisition_date = DateField('Acquisition Date', validators=[Optional()])
    acquisition_method = SelectField('Acquisition Method', choices=[
        ('', 'Select Method'),
        ('Purchase', 'Purchase'),
        ('Gift', 'Gift'),
        ('Commission', 'Commission'),
        ('Inheritance', 'Inheritance'),
        ('Trade', 'Trade'),
        ('Found', 'Found'),
        ('Other', 'Other')
    ])
    provenance = TextAreaField('Provenance/History')
    tags = StringField('Tags (comma-separated)')
    image = FileField('Artwork Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])

class SearchForm(FlaskForm):
    search_query = StringField('Search')
    artist_filter = StringField('Artist')
    medium_filter = SelectField('Medium', choices=[('', 'All')])
    style_filter = SelectField('Style', choices=[('', 'All')])
    period_filter = SelectField('Period', choices=[('', 'All')])
    size_filter = SelectField('Size', choices=[('', 'All')])
    condition_filter = SelectField('Condition', choices=[('', 'All')])
    sort_by = SelectField('Sort By', choices=[
        ('title', 'Title'),
        ('artist', 'Artist'),
        ('year_created', 'Year Created'),
        ('estimated_value', 'Value'),
        ('created_at', 'Date Added')
    ], default='title')
    sort_order = SelectField('Order', choices=[
        ('asc', 'Ascending'),
        ('desc', 'Descending')
    ], default='asc')
