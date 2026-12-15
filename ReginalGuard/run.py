
from flask import Flask, render_template

from database.database import initialize_database
from app.routes.feedback import feedback


# =========================================================
# FLASK APPLICATION
# =========================================================

app = Flask(
    __name__,
    template_folder="app/templates",
    static_folder="app/static"
)

app.secret_key = "regionalguard-secret-key"


# =========================================================
# INITIALIZE DATABASE
# =========================================================

initialize_database()


# =========================================================
# REGISTER BLUEPRINTS
# =========================================================


# Authentication

from app.routes.auth import auth

app.register_blueprint(auth)


# Feedback

app.register_blueprint(feedback)


# Settings

from app.routes.settings import settings

app.register_blueprint(settings)


# Dashboard

from app.routes.dashboard import dashboard

app.register_blueprint(dashboard)


# Message Checker

from app.routes.message_checker import message_checker

app.register_blueprint(message_checker)


# Screenshot OCR

from app.routes.screenshot_checker import screenshot_checker

app.register_blueprint(screenshot_checker)


# URL Checker

from app.routes.url_checker import url_checker

app.register_blueprint(url_checker)


# News Verification

from app.routes.news_verification import news_verification

app.register_blueprint(news_verification)


# History

from app.routes.history import history

app.register_blueprint(history)


# Analytics

from app.routes.analytics import analytics

app.register_blueprint(analytics)


# Reports

from app.routes.reports import reports

app.register_blueprint(reports)


# Scan History

from app.routes.scan_history import scan_history

app.register_blueprint(scan_history)


# Detector

from app.routes.detector import detector

app.register_blueprint(detector)


# Real-World News

from app.routes.real_world import real_world

app.register_blueprint(real_world)


# Social Media

from app.routes.social_media import social_media

app.register_blueprint(social_media)


# Forwarded Message

from app.routes.forwarded_message import forwarded_message

app.register_blueprint(forwarded_message)


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template("home.html")


# =========================================================
# PUBLIC PAGES
# =========================================================

@app.route("/features")
def features():

    return render_template("features.html")


@app.route("/how-it-works")
def how():

    return render_template("how.html")


@app.route("/about")
def about():

    return render_template("about.html")


@app.route("/contact")
def contact():

    return render_template("contact.html")


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(debug=True)
