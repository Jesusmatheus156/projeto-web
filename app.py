from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, UserMixin, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.from_object("config.Config")

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "warning"


# =======================
# MODELOS
# =======================

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(300), nullable=False)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# =======================
# ROTAS
# =======================

@app.route("/")
def home():
    if not current_user.is_authenticated:
        return redirect(url_for("login"))
    posts = Post.query.all()
    return render_template("index.html", posts=posts)


# ------------- LOGIN ---------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if not user or not check_password_hash(user.password, password):
            flash("Usuário ou senha incorretos!", "danger")
            return redirect(url_for("login"))

        login_user(user)
        flash("Login realizado com sucesso!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


# ------------- REGISTRO ---------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if User.query.filter_by(username=username).first():
            flash("Esse usuário já existe!", "danger")
            return redirect(url_for("register"))

        new_user = User(
            username=username,
            password=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Conta criada com sucesso, faça login!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Você saiu!", "info")
    return redirect(url_for("login"))


# ------------- DASHBOARD ---------------

@app.route("/dashboard")
@login_required
def dashboard():
    posts = Post.query.all()
    return render_template("dashboard.html", posts=posts)


@app.route("/post/create", methods=["GET", "POST"])
@login_required
def create_post():
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        post = Post(title=title, content=content)
        db.session.add(post)
        db.session.commit()

        flash("Post criado!", "success")
        return redirect(url_for("dashboard"))

    return render_template("create_post.html")


@app.route("/post/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_post(id):
    post = Post.query.get_or_404(id)

    if request.method == "POST":
        post.title = request.form["title"]
        post.content = request.form["content"]
        db.session.commit()

        flash("Post atualizado!", "success")
        return redirect(url_for("dashboard"))

    return render_template("edit_post.html", post=post)


@app.route("/post/delete/<int:id>")
@login_required
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()

    flash("Post excluído!", "success")
    return redirect(url_for("dashboard"))


# RUN
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
