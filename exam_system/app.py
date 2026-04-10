"""
Online Examination System - Flask + MongoDB Backend
Run: pip install flask pymongo flask-bcrypt flask-jwt-extended python-dotenv
Then: python app.py
"""

from flask import Flask, request, jsonify, render_template, session
from functools import wraps
import os, random, string, time
from datetime import datetime, timedelta

# ── Try importing optional deps gracefully ──────────────────────────────────
try:
    from pymongo import MongoClient
    from bson import ObjectId
    import bcrypt
    import jwt
    DEPS_OK = True
except ImportError:
    DEPS_OK = False
    print("⚠  Run: pip install flask pymongo flask-bcrypt PyJWT")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "exam_super_secret_2025")
JWT_SECRET   = os.environ.get("JWT_SECRET", "jwt_exam_secret_2025")
MONGO_URI    = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME      = "online_exam_system"

# ── MongoDB connection ───────────────────────────────────────────────────────
if DEPS_OK:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db     = client[DB_NAME]
    users_col    = db["users"]
    courses_col  = db["courses"]
    exams_col    = db["exams"]
    results_col  = db["results"]
    sessions_col = db["sessions"]

    # Indexes for security & performance
    users_col.create_index("email", unique=True)
    sessions_col.create_index("token", unique=True)
    sessions_col.create_index("expires_at", expireAfterSeconds=0)

# ── Seed data ────────────────────────────────────────────────────────────────
COURSES = [
    {
        "code": "CS101", "name": "Python Programming",
        "category": "Computer Science", "duration": 60,
        "icon": "🐍", "color": "#3b82f6",
        "description": "Fundamentals of Python programming language",
        "questions": [
            {"q": "What is the output of print(type([]))?", "opts": ["<class 'list'>","<class 'tuple'>","<class 'dict'>","<class 'set'>"], "ans": 0},
            {"q": "Which keyword is used to define a function in Python?", "opts": ["func","def","function","define"], "ans": 1},
            {"q": "What does len('hello') return?", "opts": ["4","5","6","Error"], "ans": 1},
            {"q": "Which of these is immutable in Python?", "opts": ["list","dict","tuple","set"], "ans": 2},
            {"q": "What is the correct way to create a virtual environment?", "opts": ["python -venv","python -m venv","virtualenv -m","venv create"], "ans": 1},
        ]
    },
    {
        "code": "DS201", "name": "Data Structures & Algorithms",
        "category": "Computer Science", "duration": 90,
        "icon": "🌲", "color": "#10b981",
        "description": "Core data structures and algorithmic thinking",
        "questions": [
            {"q": "Which data structure uses LIFO?", "opts": ["Queue","Stack","Tree","Graph"], "ans": 1},
            {"q": "Time complexity of binary search?", "opts": ["O(n)","O(n²)","O(log n)","O(1)"], "ans": 2},
            {"q": "Which traversal visits root first?", "opts": ["Inorder","Postorder","Preorder","Level-order"], "ans": 2},
            {"q": "What is the worst case of quicksort?", "opts": ["O(n log n)","O(n)","O(n²)","O(log n)"], "ans": 2},
            {"q": "A hash table lookup is on average?", "opts": ["O(n)","O(log n)","O(1)","O(n²)"], "ans": 2},
        ]
    },
    {
        "code": "ML301", "name": "Machine Learning",
        "category": "Artificial Intelligence", "duration": 90,
        "icon": "🤖", "color": "#8b5cf6",
        "description": "Foundations of machine learning and AI",
        "questions": [
            {"q": "Which algorithm is used for classification?", "opts": ["Linear Regression","K-Means","Logistic Regression","PCA"], "ans": 2},
            {"q": "What does overfitting mean?", "opts": ["Model is too simple","Model memorizes training data","Model has low variance","Model generalizes well"], "ans": 1},
            {"q": "Which metric is used for regression?", "opts": ["Accuracy","F1 Score","RMSE","AUC-ROC"], "ans": 2},
            {"q": "What is gradient descent?", "opts": ["A loss function","An optimization algorithm","A neural network","A dataset"], "ans": 1},
            {"q": "Which layer is in the middle of a neural network?", "opts": ["Input","Output","Hidden","Activation"], "ans": 2},
        ]
    },
    {
        "code": "WD101", "name": "Web Development",
        "category": "Web Technologies", "duration": 60,
        "icon": "🌐", "color": "#f59e0b",
        "description": "HTML, CSS, JavaScript and modern frameworks",
        "questions": [
            {"q": "What does CSS stand for?", "opts": ["Creative Style Sheets","Cascading Style Sheets","Computer Style Sheets","Colorful Style Sheets"], "ans": 1},
            {"q": "Which HTML tag is for a hyperlink?", "opts": ["<link>","<a>","<href>","<url>"], "ans": 1},
            {"q": "What is the correct JS syntax to change content?", "opts": ["document.getElement('p').innerHTML","document.getElementById('p').innerHTML","document.querySelector('p').content","document.find('p').text"], "ans": 1},
            {"q": "Which CSS property controls text size?", "opts": ["font-style","text-size","font-size","text-weight"], "ans": 2},
            {"q": "REST stands for?", "opts": ["Remote Execution State Transfer","Representational State Transfer","Remote State Transfer","Representational Server Transfer"], "ans": 1},
        ]
    },
    {
        "code": "CY401", "name": "Cybersecurity",
        "category": "Security", "duration": 75,
        "icon": "🔐", "color": "#ef4444",
        "description": "Network security, encryption and ethical hacking basics",
        "questions": [
            {"q": "What does SQL injection attack exploit?", "opts": ["HTML forms","Database queries","CSS vulnerabilities","JavaScript errors"], "ans": 1},
            {"q": "Which protocol ensures secure web browsing?", "opts": ["HTTP","FTP","HTTPS","SMTP"], "ans": 2},
            {"q": "What is a brute force attack?", "opts": ["Physical break-in","Trying all password combinations","Email phishing","Network sniffing"], "ans": 1},
            {"q": "What does XSS stand for?", "opts": ["Cross-Site Scripting","Cross-Server Script","Extended Security Service","External Script Source"], "ans": 0},
            {"q": "Which hashing algorithm is considered secure?", "opts": ["MD5","SHA-1","SHA-256","CRC32"], "ans": 2},
        ]
    },
    {
        "code": "DB501", "name": "Database Management",
        "category": "Data Engineering", "duration": 60,
        "icon": "🗄️", "color": "#06b6d4",
        "description": "SQL, NoSQL, MongoDB and database design",
        "questions": [
            {"q": "What does ACID stand for?", "opts": ["Atomicity Consistency Isolation Durability","Async Concurrent Isolated Data","Atomicity Concurrency Integrity Durability","Automatic Consistent Isolated Data"], "ans": 0},
            {"q": "Which is a NoSQL database?", "opts": ["MySQL","PostgreSQL","MongoDB","SQLite"], "ans": 2},
            {"q": "What is a primary key?", "opts": ["Any column","A unique identifier for a row","A foreign reference","An index"], "ans": 1},
            {"q": "SQL JOIN combines data from?", "opts": ["One table","Multiple tables","Only views","Stored procedures"], "ans": 1},
            {"q": "MongoDB stores data in?", "opts": ["Tables","Rows","Documents (BSON)","Graphs"], "ans": 2},
        ]
    },
]

def seed_courses():
    if DEPS_OK and courses_col.count_documents({}) == 0:
        for c in COURSES:
            courses_col.insert_one(c)
        print("✅ Courses seeded to MongoDB")

# ── JWT helpers ──────────────────────────────────────────────────────────────
def create_token(user_id, role):
    payload = {
        "user_id": str(user_id),
        "role": role,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=2),
        "jti": ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Token missing"}), 401
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            # Check if token is blacklisted
            if DEPS_OK and sessions_col.find_one({"token": token, "blacklisted": True}):
                return jsonify({"error": "Token revoked"}), 401
            request.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated

# ── Anti-cheat helpers ───────────────────────────────────────────────────────
def generate_exam_session():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=32))

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/register", methods=["POST"])
def register():
    if not DEPS_OK:
        return jsonify({"error": "Server dependencies not installed"}), 500
    data = request.json
    required = ["name", "email", "password", "role"]
    if not all(k in data for k in required):
        return jsonify({"error": "All fields required"}), 400
    if len(data["password"]) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    if users_col.find_one({"email": data["email"]}):
        return jsonify({"error": "Email already registered"}), 409
    hashed = bcrypt.hashpw(data["password"].encode(), bcrypt.gensalt())
    user = {
        "name": data["name"],
        "email": data["email"],
        "password": hashed,
        "role": data.get("role", "student"),
        "created_at": datetime.utcnow(),
        "login_attempts": 0,
        "locked_until": None
    }
    result = users_col.insert_one(user)
    return jsonify({"message": "Registered successfully", "user_id": str(result.inserted_id)}), 201

@app.route("/api/login", methods=["POST"])
def login():
    if not DEPS_OK:
        return jsonify({"error": "Server dependencies not installed"}), 500
    data   = request.json
    email  = data.get("email")
    passwd = data.get("password", "")
    user   = users_col.find_one({"email": email})
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    # Account lockout after 5 failed attempts
    if user.get("locked_until") and datetime.utcnow() < user["locked_until"]:
        remaining = int((user["locked_until"] - datetime.utcnow()).total_seconds())
        return jsonify({"error": f"Account locked. Try again in {remaining}s"}), 423
    if not bcrypt.checkpw(passwd.encode(), user["password"]):
        attempts = user.get("login_attempts", 0) + 1
        lock = datetime.utcnow() + timedelta(minutes=5) if attempts >= 5 else None
        users_col.update_one({"_id": user["_id"]}, {"$set": {"login_attempts": attempts, "locked_until": lock}})
        return jsonify({"error": f"Invalid credentials ({5 - attempts} attempts left)"}), 401
    users_col.update_one({"_id": user["_id"]}, {"$set": {"login_attempts": 0, "locked_until": None}})
    token = create_token(user["_id"], user["role"])
    return jsonify({"token": token, "name": user["name"], "role": user["role"]})

@app.route("/api/logout", methods=["POST"])
@token_required
def logout():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if DEPS_OK:
        sessions_col.insert_one({"token": token, "blacklisted": True, "expires_at": datetime.utcnow() + timedelta(hours=2)})
    return jsonify({"message": "Logged out"})

@app.route("/api/courses", methods=["GET"])
@token_required
def get_courses():
    if DEPS_OK:
        courses = list(courses_col.find({}, {"questions": 0}))
        for c in courses:
            c["_id"] = str(c["_id"])
        return jsonify(courses)
    # Fallback: return static data
    return jsonify([{k: v for k, v in c.items() if k != "questions"} for c in COURSES])

@app.route("/api/exam/start/<course_code>", methods=["POST"])
@token_required
def start_exam(course_code):
    user_id = request.user["user_id"]
    # Check if already attempted today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0)
    if DEPS_OK:
        existing = results_col.find_one({"user_id": user_id, "course_code": course_code, "started_at": {"$gte": today_start}})
        if existing:
            return jsonify({"error": "You have already attempted this exam today"}), 403
    course = next((c for c in COURSES if c["code"] == course_code), None)
    if not course:
        return jsonify({"error": "Course not found"}), 404
    exam_token = generate_exam_session()
    questions  = random.sample(course["questions"], min(5, len(course["questions"])))
    # Strip answers before sending
    q_sanitized = [{"q": q["q"], "opts": q["opts"], "id": i} for i, q in enumerate(questions)]
    exam_data = {
        "exam_token": exam_token,
        "user_id": user_id,
        "course_code": course_code,
        "questions_with_ans": questions,
        "started_at": datetime.utcnow(),
        "duration": course["duration"],
        "submitted": False
    }
    if DEPS_OK:
        exams_col.insert_one(exam_data)
    return jsonify({
        "exam_token": exam_token,
        "questions": q_sanitized,
        "duration_minutes": course["duration"],
        "course_name": course["name"]
    })

@app.route("/api/exam/submit", methods=["POST"])
@token_required
def submit_exam():
    data       = request.json
    exam_token = data.get("exam_token")
    answers    = data.get("answers", {})
    if not DEPS_OK:
        return jsonify({"score": 80, "total": 5, "percentage": 80, "grade": "B"})
    exam = exams_col.find_one({"exam_token": exam_token, "user_id": request.user["user_id"]})
    if not exam:
        return jsonify({"error": "Exam not found"}), 404
    if exam.get("submitted"):
        return jsonify({"error": "Exam already submitted"}), 400
    # Time limit check
    elapsed = (datetime.utcnow() - exam["started_at"]).total_seconds() / 60
    if elapsed > exam["duration"] + 2:  # 2 min grace
        return jsonify({"error": "Time limit exceeded"}), 408
    # Grade
    score = 0
    total = len(exam["questions_with_ans"])
    for i, q in enumerate(exam["questions_with_ans"]):
        if str(answers.get(str(i))) == str(q["ans"]):
            score += 1
    pct   = round((score / total) * 100, 2)
    grade = "A+" if pct >= 90 else "A" if pct >= 80 else "B" if pct >= 70 else "C" if pct >= 60 else "F"
    exams_col.update_one({"exam_token": exam_token}, {"$set": {"submitted": True}})
    results_col.insert_one({
        "user_id": request.user["user_id"],
        "course_code": exam["course_code"],
        "score": score, "total": total,
        "percentage": pct, "grade": grade,
        "started_at": exam["started_at"],
        "submitted_at": datetime.utcnow()
    })
    return jsonify({"score": score, "total": total, "percentage": pct, "grade": grade})

@app.route("/api/results", methods=["GET"])
@token_required
def get_results():
    if not DEPS_OK:
        return jsonify([])
    user_id = request.user["user_id"]
    results = list(results_col.find({"user_id": user_id}, {"_id": 0}))
    for r in results:
        if "started_at" in r:
            r["started_at"] = r["started_at"].isoformat()
        if "submitted_at" in r:
            r["submitted_at"] = r["submitted_at"].isoformat()
    return jsonify(results)

@app.route("/api/leaderboard/<course_code>", methods=["GET"])
@token_required
def leaderboard(course_code):
    if not DEPS_OK:
        return jsonify([])
    pipeline = [
        {"$match": {"course_code": course_code}},
        {"$sort": {"percentage": -1}},
        {"$limit": 10},
        {"$lookup": {"from": "users", "localField": "user_id", "foreignField": "_id", "as": "user"}},
        {"$project": {"_id": 0, "percentage": 1, "grade": 1, "score": 1, "total": 1,
                      "name": {"$arrayElemAt": ["$user.name", 0]}}}
    ]
    board = list(results_col.aggregate(pipeline))
    return jsonify(board)

if __name__ == "__main__":
    if DEPS_OK:
        seed_courses()
    app.run(debug=True, port=5000)
