from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from datetime import date

attendance_route = Blueprint("attendance", __name__)  # ✅ Renamed

@attendance_route.route('/', methods=["GET", "POST"])
def attendance():  # ✅ Renamed function
    message = ""

    if "user_id" not in session:
        return redirect(url_for("login_page"))

    reg_no = session["user_id"]
    today = date.today()

    if request.method == "POST":
        try:
            conn = pymysql.connect(
                host="localhost",
                user="root",
                password="Thesql@93457",
                database="se",
                cursorclass=pymysql.cursors.DictCursor
            )
            with conn.cursor() as cursor:
                # Check if already marked for today
                check_sql = "SELECT * FROM studentAttendance WHERE reg_no=%s AND date=%s"
                cursor.execute(check_sql, (reg_no, today))
                result = cursor.fetchone()

                if result:
                    message = "Attendance already marked for today."
                else:
                    insert_sql = "INSERT INTO studentAttendance (reg_no, date) VALUES (%s, %s)"
                    cursor.execute(insert_sql, (reg_no, today))
                    conn.commit()
                    message = "Attendance marked successfully!"
        except Exception as e:
            message = f"Error: {e}"
        finally:
            if 'conn' in locals():
                conn.close()

    return render_template("attendance.html", message=message)  # ✅ Fixed template name spelling
