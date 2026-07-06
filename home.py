from flask import Blueprint, render_template, redirect, url_for, session

home_route = Blueprint("home", __name__)

@home_route.route('/')
def home():
    if "user_name" not in session:
        return redirect(url_for("login_page"))
    return render_template("home.html", user=session["user_name"])
