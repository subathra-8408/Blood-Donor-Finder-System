from flask import Flask, render_template, request, redirect, url_for, flash, session
from db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from datetime import timedelta, datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")



@app.route("/")
def home():
    return render_template("index.html")


# Admin Selection
@app.route("/admin")
def admin_options():
    return render_template(
        "role_choice.html",
        title="Admin",
        login_url="/admin/login",
        register_url="/admin/register"
    )


# Hospital Selection
@app.route("/hospital")
def hospital_options():
    return render_template(
        "role_choice.html",
        title="Hospital",
        login_url="/hospital/login",
        register_url="/hospital/register"
    )


# Donor Selection
@app.route("/donor")
def donor_options():
    return render_template(
        "role_choice.html",
        title="Donor",
        login_url="/donor/access",
        register_url="/donor/register"
    )


# Admin Registration
@app.route("/admin/register", methods=["GET", "POST"])
def admin_register():

    if request.method == "POST":

        admin_id = request.form["admin_id"].strip()
        admin_name = request.form["admin_name"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("admin_register"))

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("admin_register"))

        cursor = connection.cursor()

        try:
            # Check whether Admin ID already exists
            cursor.execute(
                "SELECT admin_id FROM admin WHERE admin_id = %s",
                (admin_id,)
            )

            existing_admin = cursor.fetchone()

            if existing_admin:
                flash("Admin ID already exists!")
            else:
                cursor.execute(
                    """
                    INSERT INTO admin
                    (admin_id, admin_name, password_hash)
                    VALUES (%s, %s, %s)
                    """,
                    (admin_id, admin_name, hashed_password)
                )

                connection.commit()
                flash("Admin Registration Successful!")

        except Exception as e:
            connection.rollback()
            print("Error:", e)
            flash("Registration failed!")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("admin_register"))

    return render_template("admin_register.html")


# Admin Login
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        admin_id = request.form["admin_id"].strip()
        password = request.form["password"]

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("admin_login"))

        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT admin_id, admin_name, password_hash
                FROM admin
                WHERE admin_id = %s
                """,
                (admin_id,)
            )

            admin = cursor.fetchone()

            if admin and check_password_hash(
                admin["password_hash"], password
            ):
                session["admin_id"] = admin["admin_id"]
                session["admin_name"] = admin["admin_name"]

                return redirect(url_for("admin_dashboard"))

            else:
                flash("Invalid Admin ID or Password!")

        except Exception as e:
            print("Login Error:", e)
            flash("Something went wrong!")

        finally:
            cursor.close()
            connection.close()

    return render_template("admin_login.html")



# Admin Dashboard
@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("admin_login"))

    cursor = connection.cursor(dictionary=True)

    try:
        # Total Hospital Count
        cursor.execute("SELECT COUNT(*) AS total FROM hospitals")
        hospital_count = cursor.fetchone()["total"]

        # Total Donor Count
        cursor.execute("SELECT COUNT(*) AS total FROM donors")
        donor_count = cursor.fetchone()["total"]

        return render_template(
            "admin_dashboard.html",
            admin_name=session["admin_name"],
            hospital_count=hospital_count,
            donor_count=donor_count
        )

    except Exception as e:
        print("Admin Dashboard Error:", e)
        flash("Unable to load dashboard details!")
        return redirect(url_for("admin_login"))

    finally:
        cursor.close()
        connection.close()



@app.route("/admin/view-hospitals")
def admin_view_hospitals():

    if "admin_id" not in session:
        flash("Please login first!")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("admin_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                hospital_id,
                hospital_name,
                address,
                city,
                email,
                phone_no
            FROM hospitals
            ORDER BY hospital_name
        """)

        hospitals = cursor.fetchall()

        return render_template(
            "admin_view_hospitals.html",
            hospitals=hospitals
        )

    except Exception as e:
        print("Admin View Hospitals Error:", e)
        flash("Unable to load hospital details!")
        return redirect(url_for("admin_dashboard"))

    finally:
        cursor.close()
        connection.close()


@app.route("/admin/view-donors")
def admin_view_donors():

    if "admin_id" not in session:
        flash("Please login first!")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("admin_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                donor_id,
                full_name,
                father_name,
                age,
                height,
                weight,
                blood_group,
                city,
                availability
            FROM donors
            ORDER BY full_name
        """)

        donors = cursor.fetchall()

        return render_template(
            "admin_view_donors.html",
            donors=donors
        )

    except Exception as e:
        print("Admin View Donors Error:", e)
        flash("Unable to load donor details!")
        return redirect(url_for("admin_dashboard"))

    finally:
        cursor.close()
        connection.close()


# Admin Logout
@app.route("/admin/logout")
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_name", None)

    return redirect(url_for("home"))


# Hospital Registration
@app.route("/hospital/register", methods=["GET", "POST"])
def hospital_register():

    if request.method == "POST":

        hospital_id = request.form["hospital_id"].strip()
        hospital_name = request.form["hospital_name"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]
        address = request.form["address"].strip()
        city = request.form["city"].strip()
        email = request.form["email"].strip()
        phone_no = request.form["phone_no"].strip()

        # Check password
        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("hospital_register"))

        # Hash password
        hashed_password = generate_password_hash(password)

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("hospital_register"))

        cursor = connection.cursor()

        try:
            # Check duplicate Hospital ID or Email
            cursor.execute(
                """
                SELECT hospital_id FROM hospitals
                WHERE hospital_id = %s OR email = %s
                """,
                (hospital_id, email)
            )

            existing_hospital = cursor.fetchone()

            if existing_hospital:
                flash("Hospital ID or Email already exists!")

            else:
                cursor.execute(
                    """
                    INSERT INTO hospitals
                    (hospital_id, hospital_name, password_hash,
                     address, city, email, phone_no)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        hospital_id,
                        hospital_name,
                        hashed_password,
                        address,
                        city,
                        email,
                        phone_no
                    )
                )

                connection.commit()

                flash("Hospital Registration Successful!")

        except Exception as e:
            connection.rollback()
            print("Hospital Registration Error:", e)
            flash("Registration Failed!")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("hospital_register"))

    return render_template("hospital_register.html")


# Hospital Login
@app.route("/hospital/login", methods=["GET", "POST"])
def hospital_login():

    if request.method == "POST":

        hospital_id = request.form["hospital_id"].strip()
        hospital_name = request.form["hospital_name"].strip()
        password = request.form["password"]

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("hospital_login"))

        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM hospitals
                WHERE hospital_id = %s AND hospital_name = %s
                """,
                (hospital_id, hospital_name)
            )

            hospital = cursor.fetchone()

            if hospital and check_password_hash(
                hospital["password_hash"], password
            ):
                session["hospital_id"] = hospital["hospital_id"]
                session["hospital_name"] = hospital["hospital_name"]

                return redirect(url_for("hospital_dashboard"))

            else:
                flash("Invalid Hospital ID, Name or Password!")

        except Exception as e:
            print("Hospital Login Error:", e)
            flash("Login failed!")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("hospital_login"))

    return render_template("hospital_login.html")



# Hospital Dashboard
@app.route("/hospital/dashboard")
def hospital_dashboard():

    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_login"))

    cursor = connection.cursor(dictionary=True)

    try:

        # Total Registered Donors
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors
        """)

        total_donors = cursor.fetchone()["total"]

        # Total Available Donors
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors
            WHERE availability = 1
        """)

        available_donors = cursor.fetchone()["total"]

        # Blood Group-wise Available Donor Count
        cursor.execute("""
            SELECT blood_group, COUNT(*) AS total
            FROM donors
            WHERE availability = 1
            GROUP BY blood_group
        """)

        blood_group_results = cursor.fetchall()

        # Initialize all blood groups with zero
        blood_group_counts = {
            "A+": 0,
            "A-": 0,
            "B+": 0,
            "B-": 0,
            "AB+": 0,
            "AB-": 0,
            "O+": 0,
            "O-": 0
        }

        # Update actual counts
        for row in blood_group_results:
            blood_group_counts[row["blood_group"]] = row["total"]

        return render_template(
            "hospital_dashboard.html",
            hospital_name=session["hospital_name"],
            total_donors=total_donors,
            available_donors=available_donors,
            blood_group_counts=blood_group_counts
        )

    except Exception as e:
        print("Hospital Dashboard Error:", e)
        flash("Unable to load dashboard details!")
        return redirect(url_for("hospital_login"))

    finally:
        cursor.close()
        connection.close()



@app.route("/hospital/create-request", methods=["GET", "POST"])
def create_blood_request():

    # Check hospital login
    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    if request.method == "POST":

        # Get form values
        hospital_id = session["hospital_id"]
        blood_group = request.form["blood_group"]
        city = request.form["city"].strip()
        hospital_address = request.form["hospital_address"].strip()
        request_message = request.form["request_message"].strip()

        try:
            units_required = int(request.form["units_required"])

            if units_required < 1:
                flash("Units must be at least 1!")
                return redirect(url_for("create_blood_request"))

        except ValueError:
            flash("Please enter a valid number of units!")
            return redirect(url_for("create_blood_request"))

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("create_blood_request"))

        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO donation_requests
                (hospital_id, blood_group, city,
                 hospital_address, units_required,
                 request_message)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    hospital_id,
                    blood_group,
                    city,
                    hospital_address,
                    units_required,
                    request_message
                )
            )

            connection.commit()

            flash("Blood request created successfully!")
            return redirect(url_for("hospital_dashboard"))

        except Exception as e:
            connection.rollback()
            print("Blood Request Error:", e)
            flash("Unable to create blood request!")

        finally:
            cursor.close()
            connection.close()

    return render_template("create_request.html")


@app.route("/hospital/view-requests")
def hospital_view_requests():

    # Check hospital login
    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        hospital_id = session["hospital_id"]

        cursor.execute(
            """
            SELECT *
            FROM donation_requests
            WHERE hospital_id = %s
            ORDER BY created_at DESC
            """,
            (hospital_id,)
        )

        requests_list = cursor.fetchall()

        return render_template(
            "hospital_view_requests.html",
            requests=requests_list
        )

    except Exception as e:
        print("View Requests Error:", e)
        flash("Unable to load donation requests!")
        return redirect(url_for("hospital_dashboard"))

    finally:
        cursor.close()
        connection.close()



@app.route("/hospital/view-responses")
def hospital_view_responses():

    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        hospital_id = session["hospital_id"]

        cursor.execute(
            """
            SELECT
                dr.response_id,
                dr.request_id,
                dr.donor_id,
                d.full_name,
                d.blood_group,
                d.city,
                d.phone_no,
                dr.response_status,
                dr.hospital_confirmation,
                dr.responded_at
            FROM donor_responses dr
            JOIN donation_requests req
                ON dr.request_id = req.request_id
            JOIN donors d
                ON dr.donor_id = d.donor_id
            WHERE req.hospital_id = %s
            ORDER BY dr.responded_at DESC
            """,
            (hospital_id,)
        )

        responses_list = cursor.fetchall()

        return render_template(
            "hospital_view_responses.html",
            responses=responses_list
        )

    except Exception as e:
        print("Hospital View Responses Error:", e)
        flash("Unable to load donor responses!")
        return redirect(url_for("hospital_dashboard"))

    finally:
        cursor.close()
        connection.close()


@app.route("/hospital/donation-history")
def hospital_donation_history():

    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        hospital_id = session["hospital_id"]

        cursor.execute(
            """
            SELECT
                dh.donation_id,
                dh.donor_id,
                d.full_name,
                d.blood_group,
                d.phone_no,
                dh.request_id,
                dh.donation_date,
                dh.donation_status
            FROM donation_history dh
            JOIN donors d
                ON dh.donor_id = d.donor_id
            WHERE dh.hospital_id = %s
            ORDER BY dh.donation_date DESC
            """,
            (hospital_id,)
        )

        history = cursor.fetchall()

        return render_template(
            "hospital_donation_history.html",
            history=history
        )

    except Exception as e:
        print("Hospital Donation History Error:", e)
        flash("Unable to load donation history!")
        return redirect(url_for("hospital_dashboard"))

    finally:
        cursor.close()
        connection.close()



@app.route("/hospital/view-donors")
def hospital_view_donors():

    # Check hospital login
    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        # Get search values from URL
        blood_group = request.args.get("blood_group", "").strip()
        city = request.args.get("city", "").strip()

        # Show only available donors
        query = """
            SELECT
                donor_id,
                full_name,
                age,
                blood_group,
                city,
                availability
            FROM donors
            WHERE availability = 1
        """

        values = []

        # Filter by blood group
        if blood_group:
            query += " AND blood_group = %s"
            values.append(blood_group)

        # Filter by city
        if city:
            query += " AND city LIKE %s"
            values.append("%" + city + "%")

        query += " ORDER BY full_name"

        cursor.execute(query, tuple(values))

        donors_list = cursor.fetchall()

        return render_template(
            "hospital_view_donors.html",
            donors=donors_list,
            selected_blood_group=blood_group,
            selected_city=city
        )

    except Exception as e:
        print("Hospital View Donors Error:", e)
        flash("Unable to load donor details!")
        return redirect(url_for("hospital_dashboard"))

    finally:
        cursor.close()
        connection.close()



@app.route("/hospital/update-donation-status/<int:donation_id>", methods=["POST"])
def update_donation_status(donation_id):

    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        hospital_id = session["hospital_id"]

        cursor.execute(
            """
            SELECT donation_id, donation_status
            FROM donation_history
            WHERE donation_id = %s
              AND hospital_id = %s
            """,
            (donation_id, hospital_id)
        )

        donation = cursor.fetchone()

        if donation is None:
            flash("Donation record not found!")

        elif donation["donation_status"] == "Completed":
            flash("Donation is already completed!")

        else:
            cursor.execute(
                """
                UPDATE donation_history
                SET donation_status = 'Completed'
                WHERE donation_id = %s
                  AND hospital_id = %s
                """,
                (donation_id, hospital_id)
            )

            connection.commit()
            flash("Donation status updated successfully!")

    except Exception as e:
        connection.rollback()
        print("Update Donation Status Error:", e)
        flash("Unable to update donation status!")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("hospital_donation_history"))


@app.route("/hospital/confirm-response/<int:response_id>", methods=["POST"])
def hospital_confirm_response(response_id):

    if "hospital_id" not in session:
        flash("Please login first!")
        return redirect(url_for("hospital_login"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("hospital_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        hospital_id = session["hospital_id"]

        cursor.execute(
            """
            SELECT dr.response_id,
                   dr.donor_id,
                   dr.response_status,
                   dr.hospital_confirmation
            FROM donor_responses dr
            JOIN donation_requests req
                ON dr.request_id = req.request_id
            WHERE dr.response_id = %s
              AND req.hospital_id = %s
            """,
            (response_id, hospital_id)
        )

        response = cursor.fetchone()

        if response is None:
            flash("Response not found!")
        elif response["response_status"] != "Accepted":
            flash("Only accepted responses can be confirmed!")
        elif response["hospital_confirmation"] != "Waiting":
            flash("This response is already processed!")
        else:
            cursor.execute(
                """
                UPDATE donor_responses
                SET hospital_confirmation = 'Confirmed'
                WHERE response_id = %s
                """,
                (response_id,)
            )

            
            # Get request and hospital details
            cursor.execute(
                """
                SELECT request_id
                FROM donor_responses
                WHERE response_id = %s
                """,
                (response_id,)
            )

            request_data = cursor.fetchone()

            # Save donation history
            cursor.execute(
                """
                INSERT INTO donation_history
                (donor_id, hospital_id, request_id,
                 donation_date, donation_status)
                VALUES (%s, %s, %s, CURDATE(), 'Not Completed')
                """,
                (
                    response["donor_id"],
                    hospital_id,
                    request_data["request_id"]
                )
            )

            connection.commit()

            flash("Donor confirmed and history saved successfully!")


    except Exception as e:
        connection.rollback()
        print("Confirm Donor Error:", e)
        flash("Unable to confirm donor!")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("hospital_view_responses"))



# Hospital Logout
@app.route("/hospital/logout")
def hospital_logout():

    session.pop("hospital_id", None)
    session.pop("hospital_name", None)

    flash("Hospital logged out successfully!")

    return redirect(url_for("home"))



# Donor Registration
@app.route("/donor/register", methods=["GET", "POST"])
def donor_register():

    if request.method == "POST":

        # Get form details
        full_name = request.form["full_name"].strip()
        father_name = request.form["father_name"].strip()
        age = int(request.form["age"])
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        blood_group = request.form["blood_group"]
        city = request.form["city"].strip()
        full_address = request.form["full_address"].strip()
        phone_no = request.form["phone_no"].strip()
        email = request.form["email"].strip()

        # Get Availability
        availability = int(request.form["availability"])

        # Age validation
        if age < 18:
            flash("Donor age must be 18 or above!")
            return redirect(url_for("donor_register"))

        # Weight validation
        if weight < 45:
            flash("Donor weight must be at least 45 kg!")
            return redirect(url_for("donor_register"))

        # Availability validation
        if availability not in [0, 1]:
            flash("Invalid Availability!")
            return redirect(url_for("donor_register"))

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("donor_register"))

        cursor = connection.cursor()

        try:

            # Check duplicate phone number or email
            cursor.execute(
                """
                SELECT donor_id FROM donors
                WHERE phone_no = %s OR email = %s
                """,
                (phone_no, email)
            )

            existing_donor = cursor.fetchone()

            if existing_donor:

                flash("Phone Number or Email already registered!")

            else:

                # Insert donor details
                cursor.execute(
                    """
                    INSERT INTO donors
                    (
                        full_name,
                        father_name,
                        age,
                        height,
                        weight,
                        blood_group,
                        city,
                        full_address,
                        phone_no,
                        email,
                        availability
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        full_name,
                        father_name,
                        age,
                        height,
                        weight,
                        blood_group,
                        city,
                        full_address,
                        phone_no,
                        email,
                        availability
                    )
                )

                connection.commit()

                flash("Donor Registration Successful!")

        except Exception as e:

            connection.rollback()

            print("Donor Registration Error:", e)

            flash("Registration Failed!")

        finally:

            cursor.close()
            connection.close()

        return redirect(url_for("donor_register"))

    return render_template("donor_register.html")


# Donor OTP Login
@app.route("/donor/access", methods=["GET", "POST"])
def donor_access():

    if request.method == "POST":

        phone_no = request.form["phone_no"].strip()

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("donor_access"))

        cursor = connection.cursor(dictionary=True)

        try:
            # Check registered donor
            cursor.execute(
                "SELECT donor_id FROM donors WHERE phone_no = %s",
                (phone_no,)
            )

            donor = cursor.fetchone()

            if donor is None:
                flash("No donor found with this phone number!")
                return redirect(url_for("donor_access"))

            donor_id = donor["donor_id"]

            # Generate 6-digit OTP
            otp = str(secrets.randbelow(900000) + 100000)

            # Hash OTP
            otp_hash = generate_password_hash(otp)

            # OTP expires in 5 minutes
            expires_at = datetime.now() + timedelta(minutes=5)

            # Invalidate previous OTPs
            cursor.execute(
                """
                UPDATE donor_otp
                SET is_used = 1
                WHERE donor_id = %s AND is_used = 0
                """,
                (donor_id,)
            )

            # Store new OTP hash
            cursor.execute(
                """
                INSERT INTO donor_otp
                (donor_id, otp_hash, expires_at)
                VALUES (%s, %s, %s)
                """,
                (donor_id, otp_hash, expires_at)
            )

            connection.commit()

            session["pending_donor_id"] = donor_id

            # Development testing only
            print("\n================================")
            print("       DONOR LOGIN OTP")
            print("================================")
            print("Mobile Number :", phone_no)
            print("Your OTP      :", otp)
            print("Valid For     : 5 Minutes")
            print("================================\n")

            flash("OTP generated! Check VS Code terminal for testing.")

            return redirect(url_for("donor_verify_otp"))

        except Exception as e:
            connection.rollback()
            print("Donor OTP Error:", e)
            flash("OTP generation failed!")

        finally:
            cursor.close()
            connection.close()

    return render_template("donor_access.html")


# Donor OTP Verification
@app.route("/donor/verify-otp", methods=["GET", "POST"])
def donor_verify_otp():

    # Check pending donor session
    if "pending_donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    if request.method == "POST":

        otp = request.form["otp"].strip()
        donor_id = session["pending_donor_id"]

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed!")
            return redirect(url_for("donor_verify_otp"))

        cursor = connection.cursor(dictionary=True)

        try:
            # Get latest unused OTP
            cursor.execute(
                """
                SELECT otp_id, otp_hash, expires_at
                FROM donor_otp
                WHERE donor_id = %s AND is_used = 0
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (donor_id,)
            )

            otp_record = cursor.fetchone()

            if otp_record is None:
                flash("No valid OTP found. Please request a new OTP!")

            elif datetime.now() > otp_record["expires_at"]:

                cursor.execute(
                    """
                    UPDATE donor_otp
                    SET is_used = 1
                    WHERE otp_id = %s
                    """,
                    (otp_record["otp_id"],)
                )

                connection.commit()
                flash("OTP expired! Please request a new OTP.")

            elif check_password_hash(otp_record["otp_hash"], otp):

                # Mark OTP as used
                cursor.execute(
                    """
                    UPDATE donor_otp
                    SET is_used = 1
                    WHERE otp_id = %s
                    """,
                    (otp_record["otp_id"],)
                )

                connection.commit()

                # Create donor login session
                session["donor_id"] = donor_id
                session.pop("pending_donor_id", None)

                return redirect(url_for("donor_dashboard"))

            else:
                flash("Invalid OTP! Please try again.")

        except Exception as e:
            connection.rollback()
            print("OTP Verification Error:", e)
            flash("OTP verification failed!")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("donor_verify_otp"))

    return render_template("donor_otp_verify.html")


# Donor Dashboard
@app.route("/donor/dashboard")
def donor_dashboard():

    # Check donor login session
    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_access"))

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT full_name
            FROM donors
            WHERE donor_id = %s
            """,
            (session["donor_id"],)
        )

        donor = cursor.fetchone()

        if donor is None:
            session.pop("donor_id", None)
            flash("Donor account not found!")
            return redirect(url_for("donor_access"))

        return render_template(
            "donor_dashboard.html",
            donor_name=donor["full_name"]
        )

    except Exception as e:
        print("Donor Dashboard Error:", e)
        flash("Unable to load dashboard!")
        return redirect(url_for("donor_access"))

    finally:
        cursor.close()
        connection.close()


@app.route("/donor/my-responses")
def donor_my_responses():

    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        donor_id = session["donor_id"]

        cursor.execute(
            """
            SELECT
                dr.response_id,
                dr.request_id,
                dr.response_status,
                dr.hospital_confirmation,
                dr.responded_at,
                req.blood_group,
                req.city,
                req.hospital_address,
                req.units_required,
                h.hospital_name
            FROM donor_responses dr
            JOIN donation_requests req
                ON dr.request_id = req.request_id
            JOIN hospitals h
                ON req.hospital_id = h.hospital_id
            WHERE dr.donor_id = %s
            ORDER BY dr.responded_at DESC
            """,
            (donor_id,)
        )

        responses = cursor.fetchall()

        return render_template(
            "donor_my_responses.html",
            responses=responses
        )

    except Exception as e:
        print("Donor My Responses Error:", e)
        flash("Unable to load your responses!")
        return redirect(url_for("donor_dashboard"))

    finally:
        cursor.close()
        connection.close()


@app.route("/donor/donation-history")
def donor_donation_history():

    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        donor_id = session["donor_id"]

        cursor.execute(
            """
            SELECT
                dh.donation_id,
                dh.request_id,
                h.hospital_name,
                h.city,
                dh.donation_date,
                dh.donation_status
            FROM donation_history dh
            JOIN hospitals h
                ON dh.hospital_id = h.hospital_id
            WHERE dh.donor_id = %s
            ORDER BY dh.donation_date DESC
            """,
            (donor_id,)
        )

        history = cursor.fetchall()

        return render_template(
            "donation_history.html",
            history=history
        )

    except Exception as e:
        print("Donation History Error:", e)
        flash("Unable to load donation history!")
        return redirect(url_for("donor_dashboard"))

    finally:
        cursor.close()
        connection.close()



@app.route("/donor/available-requests")
def donor_available_requests():

    # Check donor login
    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:
        donor_id = session["donor_id"]

        # Get only matching blood group requests
        # and show requests only if donor is Available
        cursor.execute(
            """
            SELECT
                req.request_id,
                req.blood_group,
                req.city,
                req.hospital_address,
                req.units_required,
                req.request_message,
                req.created_at
            FROM donation_requests req
            JOIN donors d
                ON d.donor_id = %s
            WHERE req.status = 'Pending'
            AND req.blood_group = d.blood_group
            AND d.availability = 1
            ORDER BY req.created_at DESC
            """,
            (donor_id,)
        )

        requests_list = cursor.fetchall()

        return render_template(
            "donor_available_requests.html",
            requests=requests_list
        )

    except Exception as e:
        print("Donor Available Requests Error:", e)
        flash("Unable to load blood requests!")
        return redirect(url_for("donor_dashboard"))

    finally:
        cursor.close()
        connection.close()


@app.route("/donor/respond/<int:request_id>", methods=["POST"])
def donor_respond(request_id):

    # Check donor login
    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    donor_id = session["donor_id"]
    response_status = request.form.get("response_status")

    # Validate response
    if response_status not in ["Accepted", "Rejected"]:
        flash("Invalid response!")
        return redirect(url_for("donor_available_requests"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_available_requests"))

    cursor = connection.cursor()

    try:
        # Check whether request exists and is pending
        cursor.execute(
            """
            SELECT request_id
            FROM donation_requests
            WHERE request_id = %s
            AND status = 'Pending'
            """,
            (request_id,)
        )

        blood_request = cursor.fetchone()

        if blood_request is None:
            flash("This blood request is not available!")
            return redirect(url_for("donor_available_requests"))

        # Check whether donor already responded
        cursor.execute(
            """
            SELECT response_id
            FROM donor_responses
            WHERE request_id = %s AND donor_id = %s
            """,
            (request_id, donor_id)
        )

        existing_response = cursor.fetchone()

        if existing_response:
            flash("You have already responded to this request!")
            return redirect(url_for("donor_available_requests"))

        # Save donor response
        cursor.execute(
            """
            INSERT INTO donor_responses
            (request_id, donor_id, response_status,
             hospital_confirmation)
            VALUES (%s, %s, %s, %s)
            """,
            (request_id, donor_id, response_status, "Waiting")
        )

        connection.commit()

        flash("Your response submitted successfully!")

    except Exception as e:
        connection.rollback()
        print("Donor Response Error:", e)
        flash("Unable to submit your response!")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("donor_available_requests"))


# Donor Logout
@app.route("/donor/logout")
def donor_logout():

    session.pop("donor_id", None)
    session.pop("pending_donor_id", None)

    flash("Donor logged out successfully!")

    return redirect(url_for("home"))


# Donor My Profile
@app.route("/donor/profile")
def donor_profile():

    if "donor_id" not in session:
        flash("Please login first!")
        return redirect(url_for("donor_access"))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed!")
        return redirect(url_for("donor_dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT *
            FROM donors
            WHERE donor_id = %s
            """,
            (session["donor_id"],)
        )

        donor = cursor.fetchone()

        if donor is None:
            flash("Donor profile not found!")
            return redirect(url_for("donor_access"))

        return render_template(
            "donor_profile.html",
            donor=donor
        )

    except Exception as e:
        print("Donor Profile Error:", e)
        flash("Unable to load profile!")
        return redirect(url_for("donor_dashboard"))

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    app.run(debug=True)
