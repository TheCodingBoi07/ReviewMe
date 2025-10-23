from flask import Flask, render_template, request, redirect, url_for, session
from models import db, Movie, User
from urllib.parse import urlparse, urljoin
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movies.db'
app.config['SECRET_KEY'] = 'supersecretkey'

db.init_app(app)

with app.app_context():
    db.create_all()

# Make current_user available in all templates
@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return dict(current_user=user)

def is_safe_url(target):
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc

@app.route('/')
def index():
    movies = Movie.query.all()
    user_reviews = []
    if 'user_id' in session:
        user_reviews = Movie.query.filter_by(user_id=session['user_id']).all()
    return render_template('index.html', movies=movies, user_reviews=user_reviews)

@app.route('/add', methods=['GET', 'POST'])
def add_movie():
    if request.method == 'POST':
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        
        new_movie = Movie(
            title=request.form['title'],
            rating=int(request.form['rating']),
            review=request.form['review'],
            watched='watched' in request.form,
            user_id=session['user_id']
        )
        db.session.add(new_movie)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        if not username or not password:
            return render_template('register.html', error="Username and password are required! 📎")
        try:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            session['user_id'] = user.id
            return redirect(url_for('index'))
        except IntegrityError:
            db.session.rollback()
            return render_template('register.html', error="That username or email is already in use. 🗃️")
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            return redirect(url_for('index'))
        else:
            error = "Invalid username or password. Try again! 📎"
            return render_template('login.html', error=error)
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_movie(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    movie = Movie.query.get_or_404(id)

    # Only allow the owner to edit
    if movie.user_id != session['user_id']:
        return "Unauthorized", 403

    if request.method == 'POST':
        movie.title = request.form['title']
        movie.rating = int(request.form['rating'])
        movie.review = request.form['review']
        movie.watched = 'watched' in request.form
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('update.html', movie=movie)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_movie(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    movie = Movie.query.get_or_404(id)

    # Only allow the owner to delete
    if movie.user_id != session['user_id']:
        return "Unauthorized", 403

    db.session.delete(movie)
    db.session.commit()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)