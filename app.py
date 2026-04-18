from flask import Flask, render_template, request, redirect, session
import random

app = Flask(__name__)
app.secret_key = "secret123"

colors = ["#f28b82", "#fbbc04", "#fff475", "#ccff90", "#a7ffeb", "#cbf0f8", "#d7aefb"]

# USERS
def load_users():
    users = {}
    try:
        with open("users.txt") as f:
            for line in f:
                u, p = line.strip().split("|")
                users[u] = p
    except:
        pass
    return users

def save_user(u, p):
    with open("users.txt", "a") as f:
        f.write(f"{u}|{p}\n")

users = load_users()

# NOTES
def load_notes():
    notes = []
    try:
        with open("notes.txt") as f:
            for line in f:
                u, t, c, col, pin = line.strip().split("|")
                notes.append({
                    "user": u,
                    "title": t,
                    "content": c,
                    "color": col,
                    "pinned": pin == "True"
                })
    except:
        pass
    return notes

def save_notes(notes):
    with open("notes.txt", "w") as f:
        for n in notes:
            f.write(f"{n['user']}|{n['title']}|{n['content']}|{n['color']}|{n['pinned']}\n")

notes = load_notes()

# AUTH
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        u = request.form.get("username")
        p = request.form.get("password")
        users[u] = p
        save_user(u, p)
        return redirect("/login")
    return render_template("signup.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username")
        p = request.form.get("password")
        if u in users and users[u] == p:
            session["user"] = u
            return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# MAIN
@app.route("/", methods=["GET","POST"])
def home():
    if "user" not in session:
        return redirect("/login")

    global notes
    user = session["user"]

    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")

        notes.append({
            "user": user,
            "title": title,
            "content": content,
            "color": random.choice(colors),
            "pinned": False
        })
        save_notes(notes)

    user_notes = [n for n in notes if n["user"] == user]
    user_notes = sorted(user_notes, key=lambda x: x["pinned"], reverse=True)

    return render_template("index.html", notes=user_notes, user=user)

@app.route("/delete/<int:index>")
def delete(index):
    if "user" not in session:
        return redirect("/login")

    global notes
    user = session["user"]

    user_notes = [n for n in notes if n["user"] == user]

    if index < len(user_notes):
        notes.remove(user_notes[index])
        save_notes(notes)

    return redirect("/")

@app.route("/pin/<int:index>")
def pin(index):
    if "user" not in session:
        return redirect("/login")

    global notes
    user = session["user"]

    user_notes = [n for n in notes if n["user"] == user]

    if index < len(user_notes):
        note = user_notes[index]
        note["pinned"] = not note["pinned"]
        save_notes(notes)

    return redirect("/")
import os

if __name__ == "__main__":
     port = int(os.environ.get("PORT", 5000))
     app.run(host="0.0.0.0", port=port)
    
