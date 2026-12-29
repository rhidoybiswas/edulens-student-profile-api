# EduLens Student Profile API

A Python-based REST API that transforms student notes into structured student profile information.

## Project Overview

The EduLens Student Profile API allows students to submit natural-language notes describing their skills, interests, experiences, and career goals.

The application processes these notes, extracts relevant profile information, and stores the extracted data in a structured format using SQLite and SQLAlchemy.

It also maintains a history of profile updates, prevents duplicate profile entries, and supports profile item management.

## Features

- Extract structured profile information from natural-language student notes.
- Automatically create student records when required.
- Identify skills, interests, experiences, and career goals.
- Prevent duplicate profile entries.
- Reactivate previously inactive profile items.
- Support goal replacement and deactivation.
- Maintain a history of student profile updates.
- Retrieve the latest 10 profile updates.
- Validate API requests and responses.
- Handle non-existent student profiles and invalid requests.

## Technology Stack

- **Language:** Python
- **Framework:** FastAPI
- **ORM:** SQLAlchemy
- **Database:** SQLite
- **Data Validation:** Pydantic
- **Testing:** Pytest
- **API Testing:** HTTPX
- **ASGI Server:** Uvicorn

## Project Structure

```text
edulens-student-profile-api/
│
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── services/
│       └── profile_extractor.py
│
├── tests/
│   └── test_api.py
│
├── .env.example
├── .gitignore
├── AI_WORKFLOW.md
├── README.md
└── requirements.txt
```

> Note: The local SQLite database file (`edulens.db`) is excluded from version control. The application should initialize its database tables through its database configuration when required.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd edulens-student-profile-api
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

For Linux/macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure the required environment variables according to the application settings.

### 6. Run the Application

```bash
uvicorn app.main:app --reload
```

The API server will be available at:

```text
http://127.0.0.1:8000
```

## API Endpoints

The application provides two main REST API endpoints.

### 1. Update Student Profile

**Method:** `POST`

**Endpoint:**

```text
/students/{student_id}/updates
```

**Description:**

Accepts a natural-language note and extracts relevant information to update the student's profile.

**Example Request:**

```json
{
  "note": "I am learning Python and interested in backend development."
}
```

**Example Success Response:**

```json
{
  "message": "Student profile updated successfully.",
  "student_id": 101,
  "update_id": 5,
  "changes": [
    {
      "category": "goal",
      "value": "Want to improve my backend development skills",
      "action": "added"
    }
  ]
}
```

The actual response depends on the submitted note and the information extracted by the application.

### 2. Get Student Profile

**Method:** `GET`

**Endpoint:**

```text
/students/{student_id}/profile
```

**Description:**

Retrieves the student's active profile items and recent profile update history.

**Example Response Structure:**

```json
{
  "student_id": 101,
  "profile": [
    {
      "id": 1,
      "category": "skill",
      "value": "Python",
      "status": "active",
      "created_at": "2026-12-29T10:50:41",
      "updated_at": "2026-12-29T10:50:41"
    }
  ],
  "recent_updates": []
}
```

The response contains the student's profile information and recent update history.

## HTTP