from flask import Blueprint, render_template, session, redirect, url_for, request, flash
import pymysql

reqallo_route = Blueprint("reqallo", __name__)

# Utility function to connect to the DB (change these as per your config)
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="Thesql@93457",  # your db password
        db="se",  # change to your DB name
        cursorclass=pymysql.cursors.DictCursor
    )

@reqallo_route.route('/', methods=["GET", "POST"])
def reqallo():
    if "user_id" not in session:
        return redirect(url_for("login_page"))  # make sure this matches your login route

    if request.method == "POST":
        reg_no = session["user_id"]
        try:
            pre1 = int(request.form["pre1"])
            pre2 = int(request.form["pre2"])
            pre3 = int(request.form["pre3"])

            # Optional: check if preferences are unique
            if len({pre1, pre2, pre3}) < 3:
                flash("All preferences must be different!")
                return redirect(url_for("reqallo.reqallo"))

            conn = get_db_connection()
            with conn.cursor() as cursor:
                sql = "INSERT INTO roomAllocation (reg_no, pre1, pre2, pre3) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (reg_no, pre1, pre2, pre3))
                conn.commit()
            flash("Room preferences submitted successfully!")
        except Exception as e:
            print("Error inserting data:", e)
            flash("Error while submitting preferences. Try again.")
        finally:
            conn.close()

        return redirect(url_for("reqallo.reqallo"))

    return render_template("reqallo.html")
