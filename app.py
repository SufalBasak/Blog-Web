import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'super-secret-key-for-now' # In production, use an environment variable

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# In-memory storage for posts (will reset on server restart)
posts = []

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/blog")
def blog():
    return render_template("blog.html", posts=posts)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        # Mocking successful login
        session['user'] = {
            'name': 'Sufal Basak',
            'email': email,
            'join_date': datetime.now().strftime("%B %Y")
        }
        return redirect(url_for('blog'))
    return render_template("login.html")

@app.route("/signup", methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        # Mocking successful signup
        session['user'] = {
            'name': name,
            'email': email,
            'join_date': datetime.now().strftime("%B %Y")
        }
        return redirect(url_for('blog'))
    return render_template("signup.html")

@app.route("/logout")
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))

@app.route("/create", methods=['GET', 'POST'])
@login_required
def create_blog():
    if request.method == 'POST':
        title = request.form.get('title')
        subtitle = request.form.get('subtitle')
        content = request.form.get('content')
        author = "User" # hardcoded for now
        date = datetime.now().strftime("%d %b %Y")
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename

        new_post = {
            "id": str(uuid.uuid4()),
            "title": title,
            "subtitle": subtitle,
            "author": author,
            "date": date,
            "content": content,
            "image": image_filename
        }
        posts.insert(0, new_post) # Add to top
        return redirect(url_for('blog'))

    return render_template("create_blog.html")

@app.route("/edit/<string:post_id>", methods=['GET', 'POST'])
@login_required
def edit_blog(post_id):
    post = next((p for p in posts if p['id'] == post_id), None)
    if not post:
        return redirect(url_for('blog'))

    if request.method == 'POST':
        post['title'] = request.form.get('title')
        post['subtitle'] = request.form.get('subtitle')
        post['content'] = request.form.get('content')
        
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                post['image'] = filename
        
        return redirect(url_for('blog'))

    return render_template("create_blog.html", post=post)

@app.route("/delete/<string:post_id>")
@login_required
def delete_blog(post_id):
    global posts
    posts = [p for p in posts if p['id'] != post_id]
    return redirect(url_for('blog'))

@app.route("/blog/<string:post_id>")
def blog_details(post_id):
    post = next((p for p in posts if p['id'] == post_id), None)
    if not post:
        return redirect(url_for('blog'))
    return render_template("blog_details.html", post=post)

@app.route("/profile")
@login_required
def profile():
    # Filter posts by author (mocking "User" as the current author)
    user_posts = [p for p in posts if p.get('author') == session['user']['name'] or p.get('author') == 'User']
    return render_template("profile.html", user_posts=user_posts)

@app.route("/profile/edit", methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        new_name = request.form.get('name')
        # Update session user data
        session['user']['name'] = new_name
        session.modified = True # Ensure session is saved
        return redirect(url_for('profile'))
        
    return render_template("edit_profile.html")

if __name__ == "__main__":
    app.run(debug=True)
