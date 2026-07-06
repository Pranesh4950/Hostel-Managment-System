# profile.py
from flask import Blueprint, render_template, redirect, url_for, session
import calendar
from datetime import datetime
import pymysql

profile_route = Blueprint("profile", __name__)

def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='Thesql@93457',
        db='se',
        cursorclass=pymysql.cursors.DictCursor
    )

def get_attendance_for_month(reg_no, year, month):
    conn = get_connection()
    cursor = conn.cursor()

    start_date = f"{year}-{month:02d}-01"
    last_day = calendar.monthrange(year, month)[1]
    end_date = f"{year}-{month:02d}-{last_day:02d}"

    cursor.execute("""
        SELECT DATE_FORMAT(date, '%%Y-%%m-%%d') as date 
        FROM studentAttendance 
        WHERE reg_no = %s AND date BETWEEN %s AND %s
    """, (reg_no, start_date, end_date))

    records = cursor.fetchall()
    conn.close()

    return set(row["date"] for row in records)

def get_inout_history(reg_no):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Time, in_status, out_status
        FROM inoutTimeHistory
        WHERE reg_no = %s
        ORDER BY Time DESC
    """, (reg_no,))

    records = cursor.fetchall()
    conn.close()

    return records

def get_pending_complaints(stu_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, room_no, complaint_text, category
        FROM complaints
        WHERE stu_id = %s
    """, (stu_id,))

    complaints = cursor.fetchall()
    conn.close()
    return complaints

@profile_route.route('/')
def profile():
    if "user_data" not in session:
        return redirect(url_for("login_page"))

    reg_no = session["user_id"]
    today = datetime.today()
    year, month = today.year, today.month

    attended_days = get_attendance_for_month(reg_no, year, month)
    inout_history = get_inout_history(reg_no)
    pending_complaints = get_pending_complaints(reg_no)

    calendar_days = []
    _, last_day = calendar.monthrange(year, month)
    for day in range(1, last_day + 1):
        date_str = f"{year}-{month:02d}-{day:02d}"
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")

        if date_str in attended_days:
            status = "present"
        elif date_obj < today:
            status = "absent"
        else:
            status = "upcoming"

        calendar_days.append({"day": day, "status": status})

    return render_template("profile.html",
                           user=session["user_data"],
                           calendar_days=calendar_days,
                           inout_history=inout_history,
                           month_name=calendar.month_name[month],
                           year=year,
                           complaints=pending_complaints)
