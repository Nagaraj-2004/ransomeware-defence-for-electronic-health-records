from flask import Flask, render_template, request, session, redirect, send_file, url_for, flash, jsonify
import mysql.connector
import os
from cryptography.fernet import Fernet
from io import BytesIO
from flask_mail import Mail, Message
import socket
from datetime import datetime
import joblib
import pandas as pd
from scipy.sparse import hstack
import math



app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'testmailalert20@gmail.com'
app.config['MAIL_PASSWORD'] = 'qwghdvduxumxjidk'
app.config['MAIL_DEFAULT_SENDER'] = 'datasecureemail@gmail.com'

mail = Mail(app)

def send_email(remail, key):
    msg = Message('Data Breach', recipients=[remail])
    msg.body = f'Your request has been approved. Your key: {key}'
    try:
        mail.send(msg)
    except Exception as e:
        print(f'Error sending email: {str(e)}')

# MySQL configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_DATABASE'] = 'databreach'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''

# Encryption key setup
key_path = "encryption_key.key"
if not os.path.exists(key_path):
    key = Fernet.generate_key()
    with open(key_path, "wb") as key_file:
        key_file.write(key)
else:
    with open(key_path, "rb") as key_file:
        key = key_file.read()
fernet = Fernet(key)

def getip():
    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)
    return ip_address

def get_db_connection():
    return mysql.connector.connect(
        host=app.config['MYSQL_HOST'],
        database=app.config['MYSQL_DATABASE'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD']
    )




def calculate_distance(lat1, lon1, lat2, lon2):

    R = 6371000  # Earth radius in meters

    phi1 = math.radians(float(lat1))
    phi2 = math.radians(float(lat2))

    delta_phi = math.radians(float(lat2) - float(lat1))
    delta_lambda = math.radians(float(lon2) - float(lon1))

    a = math.sin(delta_phi/2) * math.sin(delta_phi/2) + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda/2) * math.sin(delta_lambda/2)

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    distance = R * c

    return distance









# =========================================================
# 🔹 MALWARE DETECTION – LOAD MODEL
# =========================================================
try:
    lgb_model = joblib.load('url_classifier_model.pkl')
    vectorizer = joblib.load('tfidf_vectorizer.pkl')
    print("✅ Malware detection model loaded")
except Exception as e:
    print("❌ Model load error:", e)
    lgb_model = None
    vectorizer = None

def analyze_url(url):
    if not lgb_model or not vectorizer:
        return "error"

    df = pd.DataFrame({'url': [url]})
    df['url_length'] = df['url'].apply(len)
    df['dot_count'] = df['url'].apply(lambda x: x.count('.'))
    df['slash_count'] = df['url'].apply(lambda x: x.count('/'))
    df['hyphen_count'] = df['url'].apply(lambda x: x.count('-'))
    df['at_count'] = df['url'].apply(lambda x: x.count('@'))
    df['query_count'] = df['url'].apply(lambda x: x.count('?'))
    df['equals_count'] = df['url'].apply(lambda x: x.count('='))
    df['digit_count'] = df['url'].apply(lambda x: sum(c.isdigit() for c in x))

    X_num = df.drop(['url'], axis=1)
    X_txt = vectorizer.transform([url])

    X = hstack([X_num.astype(float), X_txt])
    pred = lgb_model.predict(X)

    return pred[0]


# ------------------- ROUTES -------------------
@app.route('/')
def index():
    return render_template('index.html')

# @app.route('/server', methods=['GET', 'POST'])
# def server():
#     if request.method == 'POST':
#         username = request.form['username']
#         password = request.form['password']

#         # Hardcoded credentials
#         if username == 'server' and password == 'server':
#             return redirect(url_for('intrusions_list'))  # Redirect to intruders page
#         else:
#             flash('Invalid username or password', 'danger')
#             return redirect(url_for('server'))

#     return render_template('server.html')

# @app.route('/save_server_location', methods=['POST'])
# def save_server_location():
#     try:
#         data = request.get_json()

#         latitude = data.get('latitude')
#         longitude = data.get('longitude')

#         conn = mysql.connector.connect(
#             host="localhost",
#             user="root",
#             password="",
#             database="databreach"
#         )

#         cursor = conn.cursor()

#         cursor.execute("SELECT id FROM server_location LIMIT 1")
#         result = cursor.fetchone()

#         if result:
#             cursor.execute(
#                 "UPDATE server_location SET latitude=%s, longitude=%s WHERE id=%s",
#                 (latitude, longitude, result[0])
#             )
#         else:
#             cursor.execute(
#                 "INSERT INTO server_location (latitude, longitude) VALUES (%s, %s)",
#                 (latitude, longitude)
#             )

#         conn.commit()
#         cursor.close()
#         conn.close()

#         return jsonify({"status": "success"})

#     except Exception as e:
#         print("Location Error:", e)
#         return jsonify({"status": "error"})


@app.route('/server', methods=['GET', 'POST'])
def server():

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')

        if username == 'server' and password == 'server':

            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="databreach"
            )

            cursor = conn.cursor()

            cursor.execute("SELECT id FROM server_location LIMIT 1")
            result = cursor.fetchone()

            if result:
                cursor.execute(
                    "UPDATE server_location SET latitude=%s, longitude=%s WHERE id=%s",
                    (latitude, longitude, result[0])
                )
            else:
                cursor.execute(
                    "INSERT INTO server_location(latitude, longitude) VALUES(%s,%s)",
                    (latitude, longitude)
                )

            conn.commit()
            cursor.close()
            conn.close()

            return redirect(url_for('intrusions_list'))

        else:
            flash('Invalid username or password', 'danger')
            return redirect(url_for('server'))

    return render_template('server.html')



## ------------------- LOGIN / SIGNUP -------------------

# @app.route('/userlogin', methods=["GET","POST"])
# def login():
#     connection = get_db_connection()
#     cursor = connection.cursor(dictionary=True, buffered=True)
#     message = ''
#     show_pattern_login = False
#     uid = None

#     if request.method == "POST":
#         name = request.form.get('name')
#         password = request.form.get('password')

#         try:
#             cursor.execute("SELECT * FROM user WHERE name=%s AND password=%s", (name, password))
#             user = cursor.fetchone()

#             if user:
#                 if user['status'] == 'allowed':
#                     # Show pattern selection grid for login
#                     show_pattern_login = True
#                     uid = user['uid']
#                 else:
#                     message = "You are not allowed to access this page"
#             else:
#                 message = "Invalid credentials"
#         finally:
#             cursor.close()
#             connection.close()

#     return render_template(
#         'login.html',
#         message=message,
#         show_pattern_login=show_pattern_login,
#         uid=uid
#     )





@app.route('/userlogin', methods=["GET","POST"])
def login():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)

    message = ''
    show_pattern_login = False
    uid = None

    if request.method == "POST":

        name = request.form.get('name')
        password = request.form.get('password')

        user_lat = request.form.get('latitude')
        user_lon = request.form.get('longitude')

        try:

            # Step 1: Check user credentials
            cursor.execute("SELECT * FROM user WHERE name=%s AND password=%s", (name, password))
            user = cursor.fetchone()

            if user:

                if user['status'] == 'allowed':

                    # Step 2: Get server location
                    cursor.execute("SELECT latitude, longitude FROM server_location LIMIT 1")
                    server = cursor.fetchone()

                    if server:

                        server_lat = server['latitude']
                        server_lon = server['longitude']

                        # Step 3: Calculate distance
                        distance = calculate_distance(user_lat, user_lon, server_lat, server_lon)

                        print("Distance:", distance)

                        # Step 4: Check 30 meter rule
                        if distance <= 30:

                            show_pattern_login = True
                            uid = user['uid']

                        else:
                            message = "Login denied: You must be within 30 meters of the server"

                    else:
                        message = "Server location not set"

                else:
                    message = "You are not allowed to access this page"

            else:
                message = "Invalid credentials"

        finally:
            cursor.close()
            connection.close()

    return render_template(
        'login.html',
        message=message,
        show_pattern_login=show_pattern_login,
        uid=uid
    )



@app.route('/usersignup', methods=["GET","POST"])
def signup():
    connection = get_db_connection()
    cursor = connection.cursor(buffered=True)
    message = ''
    if request.method == "POST":
        name = request.form['name']
        password = request.form['password']
        email = request.form['email']
        pattern_id = request.form.get('pattern_id')  # pattern selected by user (0-8)

        if not pattern_id:
            message = "Please select your pattern!"
            return render_template('signup.html', message=message)

        try:
            cursor.execute(
                "INSERT INTO user (name, password, status, email, pattern_id) VALUES (%s,%s,%s,%s,%s)",
                (name, password, "allowed", email, pattern_id)
            )
            connection.commit()
            flash("Signup successful! Now login with your credentials.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            print(f"Signup error: {e}")
            message = "Error signing up. Username or email may already exist."
        finally:
            cursor.close()
            connection.close()
    return render_template('signup.html', message=message)

#---------------------pixel login-----------------------
@app.route('/pattern_login', methods=["POST"])
def pattern_login():
    uid = request.form.get('uid')
    clicked_pattern = request.form.get('pattern_id')  # pattern selected at login

    if not clicked_pattern:
        flash("Please select your pattern!", "danger")
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        # Fetch the stored pattern for this user
        cursor.execute("SELECT pattern_id, name FROM user WHERE uid=%s", (uid,))
        user = cursor.fetchone()
        if not user:
            flash("User not found", "danger")
            return redirect(url_for('login'))

        # Compare clicked pattern with stored pattern
        if user['pattern_id'] == clicked_pattern:
            session['uid'] = uid
            session['uname'] = user['name']
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Incorrect pattern selected!", "danger")
            return redirect(url_for('login'))

    finally:
        cursor.close()
        connection.close()


# ------------------- DASHBOARD -------------------

@app.route('/dashboard', methods=["GET", "POST"])
def dashboard():
    uid = session.get('uid')
    name = session.get('uname')
    if not uid:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)

    try:
        # Fetch user's files
        cursor.execute("SELECT * FROM files WHERE uid=%s", (uid,))
        files = cursor.fetchall()

        # Other users' files
        cursor.execute("""
            SELECT files.*, user.name AS owner_name
            FROM files
            JOIN user ON files.uid = user.uid
            WHERE files.uid != %s
        """, (uid,))
        others = cursor.fetchall()

        # Requests made by this user
        cursor.execute("""
            SELECT requests.*, files.filename, user.name AS owner_name
            FROM requests
            JOIN files ON requests.fileid = files.fid
            JOIN user ON files.uid = user.uid
            WHERE requests.rid = %s
        """, (uid,))
        my_requests = cursor.fetchall()

        # Handle file upload
        if request.method == "POST":
            file_obj = request.files.get('file')
            skey = request.form.get('skey')
            if not file_obj or not skey:
                return "File or Secret Key missing!", 400

            filename = file_obj.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            encrypted_content = fernet.encrypt(file_obj.read())
            with open(filepath, "wb") as f:
                f.write(encrypted_content)

            cursor.execute("INSERT INTO files (uid, filename, filepath, skey) VALUES (%s,%s,%s,%s)",
                           (uid, filename, filepath, skey))
            connection.commit()
            flash("File uploaded successfully!", "success")
            return redirect(url_for('dashboard'))

        return render_template('dashboard.html', name=name.upper(), files=files, others=others, my_requests=my_requests)

    finally:
        cursor.close()
        connection.close()

# =========================================================
# 🔹 MALWARE DETECTION ROUTES (NEW)
# =========================================================
@app.route('/share_url', methods=['POST'])
def share_url():
    if 'uid' not in session:
        return redirect(url_for('login'))

    url = request.form.get('url')
    receiver_id = request.form.get('receiver_id')

    if not url or not receiver_id:
        flash("Missing URL or user", "danger")
        return redirect(url_for('dashboard'))

    prediction = analyze_url(url)

    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("""
            INSERT INTO malware_links (sender_id, receiver_id, url, prediction)
            VALUES (%s, %s, %s, %s)
        """, (session['uid'], receiver_id, url, prediction))
        connection.commit()

        if prediction == 'benign':
            flash("✅ Safe URL shared", "success")
        elif prediction == 'phishing':
            flash("⚠️ Phishing URL detected", "warning")
        elif prediction == 'malware':
            flash("🚫 Malware URL detected", "danger")
        else:
            flash("⚠️ Suspicious URL detected", "warning")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('dashboard'))

#-----------------MALWARE INBOX-------------------
@app.route('/malware_inbox')
def malware_inbox():
    if 'uid' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT ml.url, ml.prediction, u.name AS sender
            FROM malware_links ml
            JOIN user u ON ml.sender_id = u.uid
            WHERE ml.receiver_id = %s
            ORDER BY ml.id DESC
        """, (session['uid'],))
        data = cursor.fetchall()
        return render_template('malware_inbox.html', data=data)
    finally:
        cursor.close()
        connection.close()

#---------------------MALWARE PAGE ----------------------
@app.route('/malware', methods=['GET', 'POST'])
def malware_page():
    if 'uid' not in session:
        return redirect(url_for('login'))

    uid = session['uid']
    name = session['uname']

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        # Fetch other users for URL sharing
        cursor.execute("SELECT uid, name FROM user WHERE uid != %s", (uid,))
        users = cursor.fetchall()

        # Fetch received malware URLs
        cursor.execute("""
            SELECT ml.url, ml.prediction, u.name AS sender
            FROM malware_links ml
            JOIN user u ON ml.sender_id = u.uid
            WHERE ml.receiver_id = %s
            ORDER BY ml.id DESC
        """, (uid,))
        inbox_links = cursor.fetchall()

        # Handle URL sharing form
        if request.method == "POST":
            url = request.form.get('url')
            receiver_id = request.form.get('receiver_id')

            if url and receiver_id:
                prediction = analyze_url(url)
                cursor.execute("""
                    INSERT INTO malware_links (sender_id, receiver_id, url, prediction)
                    VALUES (%s, %s, %s, %s)
                """, (uid, receiver_id, url, prediction))
                connection.commit()
                flash(f"URL shared! Prediction: {prediction.upper()}", "success")

            return redirect(url_for('malware_page'))

        return render_template('malware.html', name=name.upper(), users=users, inbox_links=inbox_links)

    finally:
        cursor.close()
        connection.close()

# ------------------- REQUEST FILE -------------------

@app.route('/request/<int:fid>/<int:oid>')
def request_file(fid, oid):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM requests WHERE rid=%s AND fileid=%s", (session['uid'], fid))
        existing_request = cursor.fetchone()

        if existing_request:
            flash("You already requested this file!", "warning")
        else:
            cursor.execute("INSERT INTO requests (rid, rname, fileid, ownerid, status) VALUES (%s,%s,%s,%s,%s)",
                           (session['uid'], session['uname'], fid, oid, "pending"))
            connection.commit()
            flash("Request sent successfully!", "success")
        return redirect(url_for('dashboard'))
    finally:
        cursor.close()
        connection.close()

# ------------------- VIEW REQUESTS MADE BY LOGGED-IN USER -------------------

@app.route('/yourrequest', methods=["GET"])
def your_requests():
    uid = session.get('uid')
    if not uid:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("""
            SELECT requests.*, files.filename, user.name AS owner_name
            FROM requests
            JOIN files ON requests.fileid = files.fid
            JOIN user ON files.uid = user.uid
            WHERE requests.rid = %s
        """, (uid,))
        my_requests = cursor.fetchall()
        return render_template('yourrequest.html', my_requests=my_requests)
    finally:
        cursor.close()
        connection.close()

# ------------------- VIEW REQUESTS FOR OWNER (TO APPROVE/DENY + UNBLOCK) -------------------

@app.route('/requests', methods=["GET"])
def get_requests():
    uid = session.get('uid')
    if not uid:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("""
            SELECT r.id, r.rid, r.fileid, r.status AS request_status,
                   f.filename,
                   u.name AS rname, u.email, u.uid AS ruid, u.status AS user_status
            FROM requests r
            JOIN files f ON r.fileid = f.fid
            JOIN user u ON r.rid = u.uid
            WHERE f.uid = %s
        """, (uid,))
        requests_data = cursor.fetchall()
        return render_template('requests.html', requests=requests_data)
    finally:
        cursor.close()
        connection.close()

# ------------------- UNBLOCK USER -------------------

@app.route('/unblock_ajax/<int:uid>')
def unblock_ajax(uid):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("UPDATE user SET status='allowed' WHERE uid=%s", (uid,))
        connection.commit()

        if cursor.rowcount > 0:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'User not found or already allowed'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        cursor.close()
        connection.close()

# ------------------- SEND KEY AFTER ACCEPTING REQUEST -------------------

@app.route('/send_key', methods=['POST'])
def send_key():
    rid = request.form.get('rid')
    fid = request.form.get('fid')
    key = request.form.get('key')
    email = request.form.get('email')

    if not (rid and fid and key and email):
        flash("Missing data to send key", "danger")
        return redirect(url_for('get_requests'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        # Update request status to allowed and save the key
        cursor.execute("UPDATE requests SET status='allowed', skey=%s WHERE rid=%s AND fileid=%s", (key, rid, fid))
        connection.commit()

        # Send email with key
        try:
            send_email(email, key)
            flash(f"Key sent successfully to {email}", "success")
        except Exception as e:
            flash(f"Failed to send email: {str(e)}", "danger")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('get_requests'))

# ------------------- APPROVE / DENY (old style, keep if needed) -------------------

@app.route('/allow/<int:rid>/<int:fid>')
def allow(rid, fid):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM files WHERE fid=%s", (fid,))
        file = cursor.fetchone()
        if not file:
            return "File not found", 404

        # Update request to allowed and send key
        cursor.execute("UPDATE requests SET status='allowed', skey=%s WHERE rid=%s AND fileid=%s",
                       (file['skey'], rid, fid))
        connection.commit()

        cursor.execute("SELECT * FROM user WHERE uid=%s", (rid,))
        user = cursor.fetchone()
        if user:
            send_email(user['email'], file['skey'])

        flash(f"Request approved! Key sent to {user['email']}", "success")
        return redirect(url_for('get_requests'))
    finally:
        cursor.close()
        connection.close()

@app.route('/deny/<int:rid>/<int:fid>')
def deny(rid, fid):
    connection = get_db_connection()
    cursor = connection.cursor(buffered=True)
    try:
        cursor.execute("UPDATE requests SET status='denied' WHERE rid=%s AND fileid=%s", (rid, fid))
        connection.commit()
        flash("Request denied!", "warning")
        return redirect(url_for('get_requests'))
    finally:
        cursor.close()
        connection.close()

# ------------------- DOWNLOAD FILE -------------------

@app.route('/download/<int:fid>', methods=["POST"])
def download(fid):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    current_date = datetime.now().date()
    ipaddress = getip()
    try:
        skey = request.form.get('key')
        cursor.execute("SELECT * FROM files WHERE fid=%s", (fid,))
        file = cursor.fetchone()
        if not file:
            return "File not found", 404

        if skey == file['skey']:
            filepath = file['filepath']
            if os.path.exists(filepath):
                with open(filepath, "rb") as f:
                    encrypted_content = f.read()
                decrypted_content = fernet.decrypt(encrypted_content)
                file_stream = BytesIO(decrypted_content)
                file_stream.seek(0)

                cursor.execute("INSERT INTO downloads (ownerid, uid, uname, filename, date) VALUES (%s,%s,%s,%s,%s)",
                               (file['uid'], session['uid'], session['uname'], file['filename'], current_date))
                connection.commit()

                return send_file(file_stream, as_attachment=True, download_name=file['filename'])
            else:
                return "File missing on server", 404
        else:
            session['wrong'] = session.get('wrong', 0) + 1
            if session['wrong'] > 3:
                cursor.execute("UPDATE user SET status='blocked' WHERE uid=%s", (session['uid'],))
                cursor.execute("INSERT INTO intrusion (ownerid, uid, uname, ipaddress, filename, date) VALUES (%s,%s,%s,%s,%s,%s)",
                               (file['uid'], session['uid'], session['uname'], ipaddress, file['filename'], current_date))
                connection.commit()
                return redirect(url_for('logout'))
            flash("Wrong key entered!", "warning")
            return redirect(url_for('dashboard'))
    finally:
        cursor.close()
        connection.close()

# ------------------- DOWNLOADS LIST -------------------

@app.route('/downloads')
def downloads_list():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM downloads")
        data = cursor.fetchall()
        return render_template('totaldownloads.html', data=data)
    finally:
        cursor.close()
        connection.close()

# ------------------- INTRUSIONS -------------------

@app.route('/intrusions')
def intrusions_list():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("""
            SELECT i.ownerid, i.uname, i.ipaddress,
                   i.filename, i.date, u.uid, u.status
            FROM intrusion i
            JOIN user u ON i.uid = u.uid
        """)
        data = cursor.fetchall()
        return render_template('intruders.html', data=data)
    finally:
        cursor.close()
        connection.close()

#------------------- UNSAFE URLS -------------------
@app.route('/unsafe_urls')
def unsafe_urls():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("""
            SELECT ml.url, ml.prediction,
                   u1.name AS sender,
                   u2.name AS receiver
            FROM malware_links ml
            JOIN user u1 ON ml.sender_id = u1.uid
            JOIN user u2 ON ml.receiver_id = u2.uid
            WHERE ml.prediction != 'benign'
            ORDER BY ml.id DESC
        """)
        data = cursor.fetchall()
        return render_template('unsafe_urls.html', data=data)
    finally:
        cursor.close()
        connection.close()

# ------------------- LOGOUT -------------------

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ------------------- RUN -------------------

if __name__ == '__main__':
    app.run(debug=True, port=5001)
