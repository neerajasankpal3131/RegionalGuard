
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.database import get_connection


# =========================================================
# AUTHENTICATION BLUEPRINT
# =========================================================

auth = Blueprint("auth", __name__)


# =========================================================
# SIGNUP
# =========================================================

@auth.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        # -------------------------------------------------
        # GET FORM DATA
        # -------------------------------------------------

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        terms = request.form.get("terms")


        # -------------------------------------------------
        # VALIDATE NAME
        # -------------------------------------------------

        if not name:

            flash("Please enter your full name.", "error")

            return render_template("signup.html")

        if len(name) > 100:

            flash("Name must not exceed 100 characters.", "error")

            return render_template("signup.html")


        # -------------------------------------------------
        # VALIDATE EMAIL
        # -------------------------------------------------

        if not email or len(email) > 150 or "@" not in email:

            flash("Please enter a valid email address.", "error")

            return render_template("signup.html")


        # -------------------------------------------------
        # VALIDATE PASSWORD
        # -------------------------------------------------

        if len(password) < 8:

            flash(
                "Password must contain at least 8 characters.",
                "error"
            )

            return render_template("signup.html")


        # -------------------------------------------------
        # CONFIRM PASSWORD
        # -------------------------------------------------

        if password != confirm_password:

            flash("Passwords do not match.", "error")

            return render_template("signup.html")


        # -------------------------------------------------
        # VALIDATE TERMS
        # -------------------------------------------------

        if not terms:

            flash(
                "Please agree to the terms before creating an account.",
                "error"
            )

            return render_template("signup.html")


        # -------------------------------------------------
        # HASH PASSWORD
        # -------------------------------------------------

        password_hash = generate_password_hash(password)


        # -------------------------------------------------
        # SAVE USER IN DATABASE
        # -------------------------------------------------

        connection = None

        try:

            connection = get_connection()

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO users
                (name, email, password_hash)
                VALUES (?, ?, ?)
            """, (
                name,
                email,
                password_hash
            ))

            connection.commit()

            flash(
                "Your account has been created successfully. Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))


        except Exception as error:

            if connection:

                connection.rollback()

            # ---------------------------------------------
            # CHECK DUPLICATE EMAIL
            # ---------------------------------------------

            if "UNIQUE constraint failed" in str(error):

                flash(
                    "An account with this email already exists.",
                    "error"
                )

                return render_template("signup.html")

            print("SIGNUP DATABASE ERROR:", error)

            flash(
                "Unable to create your account. Please try again.",
                "error"
            )

            return render_template("signup.html")


        finally:

            if connection:

                connection.close()


    return render_template("signup.html")


# =========================================================
# LOGIN
# =========================================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # -------------------------------------------------
        # GET FORM DATA
        # -------------------------------------------------

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")


        # -------------------------------------------------
        # VALIDATE INPUT
        # -------------------------------------------------

        if not email or not password:

            flash(
                "Please enter your email and password.",
                "error"
            )

            return render_template("login.html")


        connection = None

        try:

            connection = get_connection()

            cursor = connection.cursor()

            # ---------------------------------------------
            # FIND USER
            # ---------------------------------------------

            cursor.execute("""
                SELECT id, name, email, password_hash
                FROM users
                WHERE email = ?
            """, (email,))

            user = cursor.fetchone()


            # ---------------------------------------------
            # VERIFY PASSWORD
            # ---------------------------------------------

            if user and check_password_hash(
                user["password_hash"],
                password
            ):

                # -----------------------------------------
                # CREATE USER SESSION
                # -----------------------------------------

                session.clear()

                session["user_id"] = user["id"]

                session["user_name"] = user["name"]

                session["user_email"] = user["email"]

                session.permanent = (
                    request.form.get("remember") == "on"
                )

                flash(
                    "Login successful. Welcome to RegionalGuard!",
                    "success"
                )

                return redirect("/dashboard")


            # ---------------------------------------------
            # INVALID CREDENTIALS
            # ---------------------------------------------

            flash(
                "Invalid email address or password.",
                "error"
            )

            return render_template("login.html")


        except Exception as error:

            print("LOGIN DATABASE ERROR:", error)

            flash(
                "Unable to log in right now. Please try again.",
                "error"
            )

            return render_template("login.html")


        finally:

            if connection:

                connection.close()


    return render_template("login.html")


# =========================================================
# LOGOUT
# =========================================================

@auth.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))
