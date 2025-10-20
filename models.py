from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True) # Integer (Unique ID)
    title = db.Column(db.String(150), nullable=False) # String (Movie title)
    rating = db.Column(db.Integer, nullable=False) # Integer (Star rating)
    review = db.Column(db.String(500), nullable=True) # String (Short review)
    watched = db.Column(db.Boolean, default=False) # Boolean (optional: have you seen it yet?)
  
    def __repr__(self):
        return f'<Movie {self.id} "{self.title}" rating={self.rating}>'
    