
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

from recommender import recommend_internships
from resume_parser import process_resume
from database import (
    init_db,
    create_user,
    get_user_by_email
)

import os

app = Flask(__name__)

# Session security
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "internmatch-dev-change-this-secret-key"
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Initialize database
init_db()


# Login protection
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# Signup page
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("signup"))

        if len(name) > 100 or len(email) > 254:
            flash("Name or email is too long.")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("signup"))

        password_hash = generate_password_hash(password)

        success = create_user(name, email, password_hash)

        if not success:
            flash("This email is already registered.")
            return redirect(url_for("signup"))

        flash("Account created successfully! Please login.")
        return redirect(url_for("login"))

    return render_template("signup.html")


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = get_user_by_email(email)

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session.permanent = True

            return redirect(url_for("home"))

        flash("Invalid email or password.")

    return render_template("login.html")


# Logout
@app.route("/logout")
def logout():

    session.clear()
    flash("You have been logged out successfully.")

    return redirect(url_for("login"))


# Main recommendation page
@app.route("/", methods=["GET", "POST"])
@login_required
def home():

    recommendations = None
    student_skills = ""
    extracted_skills = []
    error = None

    if request.method == "POST":

        resume = request.files.get("resume")
        manual_skills = request.form.get("skills", "").strip()

        try:

            # Option 1: Process uploaded resume
            if resume and resume.filename:

                if not resume.filename.lower().endswith((".pdf", ".docx")):
                    raise ValueError(
                        "Please upload a PDF or DOCX resume."
                    )

                resume_text, extracted_skills = process_resume(resume)

                if not extracted_skills:
                    raise ValueError(
                        "No matching skills found in your resume. "
                        "Please enter your skills manually."
                    )

                student_skills = ", ".join(extracted_skills)

            # Option 2: Use manually entered skills
            elif manual_skills:

                student_skills = manual_skills

            else:
                raise ValueError(
                    "Please upload your resume or enter your skills."
                )

            # Generate internship recommendations
            results = recommend_internships(
                student_skills,
                top_n=10
            )

            results = results.fillna("")

            recommendations = results.to_dict(
                orient="records"
            )

        except Exception as e:
            error = str(e)

    return render_template(
        "index.html",
        recommendations=recommendations,
        student_skills=student_skills,
        extracted_skills=extracted_skills,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
