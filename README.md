# Skill Exchange Platform

A web-based **Skill Exchange Platform** built for college communities, enabling students to share their skills, discover learning opportunities, connect with peers, and collaborate through a secure and interactive environment.

## Overview

The platform allows students to:

* Create accounts and manage profiles
* Offer skills they can teach
* Browse and search skills shared by others
* Send learning requests
* Accept or reject requests
* Communicate through private messaging after request approval
* Post and view public announcements
* Build peer-to-peer learning connections within the college ecosystem

---

## Features

### User Authentication

* Secure registration and login
* Password hashing using Werkzeug Security
* Session-based authentication
* Logout functionality

### Skill Management

* Add skills for teaching
* Categorize skills
* Specify skill level and availability
* View detailed skill information

### Skill Discovery

* Browse all available skills
* Search skills by name
* Filter skills by category

### Learning Requests

* Send requests to learn a skill
* Prevent duplicate requests
* View request status
* Accept or reject requests

### Private Messaging

* Messaging available only after request approval
* Secure conversation access
* Real-time style chat interface
* Organized conversation list

### Public Announcement Board

* Share study groups
* Promote workshops and events
* Collaboration opportunities
* Search announcements

### Security

* Password hashing
* Route protection using decorators
* Session management
* Input validation
* Parameterized SQL queries
* Authorization checks

---

## Technology Stack

### Backend

* Python 3.10+
* Flask
* MySQL
* mysql-connector-python
* Jinja2 Templates

### Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap 5

### Security

* Werkzeug Security
* Session Authentication

---

## Project Structure

```text
skill_exchange/
│
├── app.py
│
├── config/
│   └── db_config.py
│
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── add_skill.html
│   ├── add_learning.html
│   ├── browse_skills.html
│   ├── skill_detail.html
│   ├── my_requests.html
│   ├── about.html
│   ├── messages.html
│   ├── chat.html
│   ├── announcements.html
│   └── add_announcement.html
│
├── static/
│   ├── css/
│   └── js/
│
├── requirements.txt
│
└── database.sql
```

---

## Database Schema

### Users

Stores student account information.

| Column     | Type         |
| ---------- | ------------ |
| id         | INT          |
| name       | VARCHAR(100) |
| email      | VARCHAR(100) |
| department | VARCHAR(50)  |
| year       | VARCHAR(20)  |
| password   | VARCHAR(255) |
| created_at | TIMESTAMP    |

---

### Skills

Stores skills offered by users.

| Column       | Type         |
| ------------ | ------------ |
| id           | INT          |
| skill_name   | VARCHAR(100) |
| category     | VARCHAR(50)  |
| level        | VARCHAR(50)  |
| description  | TEXT         |
| availability | VARCHAR(100) |
| user_id      | INT          |

---

### Requests

Stores learning requests.

| Column       | Type |
| ------------ | ---- |
| id           | INT  |
| requester_id | INT  |
| skill_id     | INT  |
| message      | TEXT |
| status       | ENUM |

---

### Conversations

Stores approved learning connections.

| Column     | Type |
| ---------- | ---- |
| id         | INT  |
| request_id | INT  |

---

### Messages

Stores chat messages.

| Column          | Type |
| --------------- | ---- |
| id              | INT  |
| conversation_id | INT  |
| sender_id       | INT  |
| message         | TEXT |

---

### Announcements

Stores public posts.

| Column  | Type         |
| ------- | ------------ |
| id      | INT          |
| title   | VARCHAR(150) |
| content | TEXT         |
| user_id | INT          |

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/skill-exchange-platform.git
cd skill-exchange-platform
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate environment:

Windows

```bash
venv\Scripts\activate
```

Linux/Mac

```bash
source venv/bin/activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure Database

Create MySQL database:

```sql
CREATE DATABASE skill_exchange_db;
```

Import schema:

```bash
mysql -u root -p skill_exchange_db < database.sql
```

---

### 5. Configure Database Connection

Edit:

```python
config/db_config.py
```

Example:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",
    "database": "skill_exchange_db"
}
```

---

### 6. Run Application

```bash
python app.py
```

Application will start at:

```text
http://127.0.0.1:5000
```

---

## User Workflow

### Skill Provider

1. Register/Login
2. Add a skill
3. Receive learning requests
4. Accept or reject requests
5. Chat with approved learners
6. Share announcements

### Learner

1. Register/Login
2. Browse skills
3. Send learning requests
4. Wait for approval
5. Start private conversation
6. Learn from peers

---

## Security Features

* Password hashing using `generate_password_hash()`
* Password verification using `check_password_hash()`
* Session-based authentication
* Login-required route protection
* Authorization checks
* Duplicate request prevention
* Parameterized SQL queries
* Input validation and sanitization
* Secure access to chats

---

## Future Enhancements

* Real-time messaging using WebSockets
* Skill ratings and reviews
* User profile pictures
* Email notifications
* Video meeting integration
* Skill recommendation engine
* AI-powered matching system
* Admin dashboard
* Report and moderation system
* Mobile application support

---

## Learning Outcomes

This project demonstrates:

* Full-Stack Web Development
* Flask Application Architecture
* Authentication & Authorization
* MySQL Database Design
* CRUD Operations
* Secure Coding Practices
* Session Management
* Responsive UI Development
* Peer-to-Peer Platform Design

---

## License

This project is developed for educational and academic purposes.

---

## Author

**Skill Exchange Platform**

A collaborative learning ecosystem designed to connect students through knowledge sharing, peer mentoring, and skill development.
