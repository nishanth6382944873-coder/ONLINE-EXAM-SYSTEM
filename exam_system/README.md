# ExamVault — Online Examination System
## Flask + MongoDB + Secure JWT

---

## 📁 Project Structure
```
exam_system/
├── app.py              ← Flask backend (API + routes)
├── requirements.txt    ← Python dependencies
├── .env                ← Environment variables (create this)
└── templates/
    └── index.html      ← Full frontend SPA
```

---

## ⚡ Quick Start

### 1. Install MongoDB
- Download: https://www.mongodb.com/try/download/community
- Start service: `mongod --dbpath /data/db`

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Create `.env` file (optional, defaults work)
```
SECRET_KEY=your_super_secret_key_here
JWT_SECRET=your_jwt_secret_here
MONGO_URI=mongodb://localhost:27017/
```

### 4. Run the server
```bash
python app.py
```

### 5. Open in browser
```
http://localhost:5000
```

---

## 🔐 Security Features

| Feature | Implementation |
|---|---|
| Password Hashing | bcrypt (salt rounds=12) |
| Authentication | JWT tokens (2hr expiry) |
| Account Lockout | 5 failed attempts → 5min lock |
| Token Blacklist | Revoked tokens stored in MongoDB |
| Tab-switch Detection | Visibility API + window blur |
| Copy/Paste Block | Keyboard event prevention |
| Right-click Disable | During active exam |
| Anti-cheat Warnings | 3 violations → auto-submit |
| Time-limit Enforcement | Server-side + client-side |
| One Attempt Per Day | Checked server-side per course |
| Answer Shuffling | Random question selection |
| Answer Stripping | Correct answers never sent to client |

---

## 📚 Available Courses (6)

| Code | Course | Duration |
|---|---|---|
| CS101 | Python Programming | 60 min |
| DS201 | Data Structures & Algorithms | 90 min |
| ML301 | Machine Learning | 90 min |
| WD101 | Web Development | 60 min |
| CY401 | Cybersecurity | 75 min |
| DB501 | Database Management | 60 min |

---

## 🗄️ MongoDB Collections

- **users** — Registered users, hashed passwords, lockout tracking
- **courses** — Course definitions with questions
- **exams** — Active/completed exam sessions
- **results** — Student results and scores
- **sessions** — Blacklisted JWT tokens

---

## 🌐 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/register` | ❌ | Register new user |
| POST | `/api/login` | ❌ | Login, get JWT |
| POST | `/api/logout` | ✅ | Revoke token |
| GET | `/api/courses` | ✅ | List all courses |
| POST | `/api/exam/start/<code>` | ✅ | Start exam session |
| POST | `/api/exam/submit` | ✅ | Submit answers |
| GET | `/api/results` | ✅ | Get user results |
| GET | `/api/leaderboard/<code>` | ✅ | Course leaderboard |

---

## 🎨 Frontend Features (Demo Mode)
The frontend works WITHOUT a running server in **Demo Mode**:
- All 6 courses browsable
- Full exam interface with timer
- Anti-cheat protection
- Result scoring

When connected to Flask+MongoDB: full persistence, login, history, leaderboard.
