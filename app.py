from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from models import db, Movie

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movies.db'
app.config['SQALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

@app.before_first_request
def create_tables():
    db.create_all()

@app.route('/')
def index():

    movies = Movie.query.all()
    return render_template('index.html', movies=movies)

if __name__ == '__main__':
    app.run(debug=True)