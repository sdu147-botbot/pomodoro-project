from flask import Flask, render_template, request, redirect, session, g, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-prod"  # 개발용, 배포시에는 환경변수로 대체

DATABASE = "pomodoro.db"

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

@app.route("/")
def index():
    user = None
    if session.get("user_id"):
        cur = get_db().execute("SELECT username FROM users WHERE id = ?", (session["user_id"],))
        row = cur.fetchone()
        if row:
            user = row["username"]
    return render_template("index.html", user=user)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            return "아이디와 비밀번호를 입력하세요", 400
        hashed = generate_password_hash(password)
        db = get_db()
        try:
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
            db.commit()
        except sqlite3.IntegrityError:
            return "이미 존재하는 사용자입니다", 400
        return redirect(url_for("index"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        cur = get_db().execute("SELECT id, password FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        if row and check_password_hash(row["password"], password):
            session["user_id"] = row["id"]
            return redirect(url_for("index"))
        return "로그인 실패", 401
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("index"))

@app.route("/letters", methods=["GET", "POST"])
def letters():
    db = get_db()
    if request.method == "POST":
        if not session.get("user_id"):
            return "로그인 필요", 401
        content = request.form.get("content", "").strip()
        if not content:
            return "내용을 입력하세요", 400
        db.execute("INSERT INTO letters (sender_id, content) VALUES (?, ?)", (session["user_id"], content))
        db.commit()
        return redirect(url_for("letters"))
    else:
        cur = db.execute("""
            SELECT l.id, l.content, l.created_at, u.username as sender
            FROM letters l LEFT JOIN users u ON l.sender_id = u.id
            ORDER BY l.created_at DESC
        """)
        rows = cur.fetchall()
        return render_template("letters.html", letters=rows)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)