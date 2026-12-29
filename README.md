# EduLens Student Profile API

A Python-based REST API that transforms natural-language student notes into structured student profile information.

## Project Overview

The EduLens Student Profile API enables students to submit natural-language notes describing their skills, interests, experiences, and career goals.

The application extracts relevant information from submitted notes and updates the student's profile using SQLite and SQLAlchemy.

It also maintains profile update history, prevents duplicate profile entries, supports profile item deactivation, and allows students to retrieve their current profile information.

## Features

- Extract structured profile information from natural-language notes.
- Automatically create student records when required.
- Identify skills, interests, experiences, and career goals.
- Prevent duplicate profile entries.
- Reactivate previously inactive profile items.
- Deactivate profile items when students indicate they are no longer relevant.
- Support goal replacement.
- Maintain a history of student profile updates.
- Retrieve the latest 10 profile updates.
- Validate API requests and responses using Pydantic.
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
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   └── services/
│       ├── __init__.py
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

**Note:** The local SQLite database file (`edulens.db`) and virtual environment are excluded from version control. Database tables are initialized by the application when required.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/rhidoybiswas/edulens-student-profile-api.git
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

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

The application provides two main REST API endpoints.

### 1. Update Student Profile

**Method:** POST

**Endpoint:**

```http
/students/{student_id}/updates
```

**Description:**

Accepts a natural-language note and extracts relevant information to update the student's profile.

The application identifies new profile information, processes existing profile items, prevents duplicate entries, and records the resulting changes in the update history.

**Example Request:**

The following request was used in the Student ID `103` profile update test.

```json
{
  "note": "I dropped biology club, built a Discord bot in TypeScript, and now want a remote backend internship."
}
```

**Example Success Response (HTTP 200):**

The following response is based on the successful POST test for Student ID `103`.

```json
{
  "message": "Student profile updated successfully.",
  "student_id": 103,
  "update_id": 10,
  "changes": [
    {
      "category": "skill",
      "value": "TypeScript",
      "action": "added"
    },
    {
      "category": "experience",
      "value": "Built a discord bot in typescript",
      "action": "added"
    },
    {
      "category": "goal",
      "value": "remote backend internship",
      "action": "added"
    },
    {
      "category": "interest",
      "value": "biology club",
      "action": "deactivated"
    }
  ]
}
```

**Response Field Description:**

| Field | Description |
|---|---|
| `message` | Operation status message |
| `student_id` | ID of the student |
| `update_id` | ID of the recorded profile update |
| `changes` | List of changes made to the profile |
| `category` | Type of profile information |
| `value` | Extracted profile information |
| `action` | Action performed, such as `added` or `deactivated` |

**Key Behavior Demonstrated:**

- TypeScript was identified and added as a skill.
- Discord bot development was identified as experience.
- Remote backend internship was identified as a career goal.
- Biology club was deactivated because the student indicated that they had dropped it.

This demonstrates that the API can process both new profile information and changes to existing profile items.

### 2. Get Student Profile

**Method:** GET

**Endpoint:**

```http
/students/{student_id}/profile
```

**Description:**

Retrieves the student's active profile information and recent profile update history.

For Student ID `103`, the expected profile state following the successful POST operation includes:

- TypeScript as an active skill.
- Discord bot development as an active experience.
- Remote backend internship as an active goal.
- Biology club excluded from active profile items because it was deactivated.

**Example Response Structure (HTTP 200):**

The following illustrates the expected profile data after the Student ID `103` update. It is a representative example, not a verbatim captured GET response.

```json
{
  "student_id": 103,
  "profile": [
    {
      "id": "<actual_profile_item_id>",
      "category": "skill",
      "value": "TypeScript",
      "status": "active",
      "created_at": "<actual_timestamp>",
      "updated_at": "<actual_timestamp>"
    },
    {
      "id": "<actual_profile_item_id>",
      "category": "experience",
      "value": "Built a discord bot in typescript",
      "status": "active",
      "created_at": "<actual_timestamp>",
      "updated_at": "<actual_timestamp>"
    },
    {
      "id": "<actual_profile_item_id>",
      "category": "goal",
      "value": "remote backend internship",
      "status": "active",
      "created_at": "<actual_timestamp>",
      "updated_at": "<actual_timestamp>"
    }
  ],
  "recent_updates": [
    "<recent profile update history>"
  ]
}
```

**Response Field Description:**

| Field | Description |
|---|---|
| `student_id` | ID of the requested student |
| `profile` | List of active profile items |
| `id` | Unique profile item ID |
| `category` | Profile information category |
| `value` | Stored profile information |
| `status` | Current profile item status |
| `created_at` | Profile item creation timestamp |
| `updated_at` | Last modification timestamp |
| `recent_updates` | Recent profile update history |

The endpoint returns up to the latest 10 profile update records.

## Error Handling

The API handles invalid requests and non-existent student profiles.

| Scenario | HTTP Status |
|---|---|
| Successful profile update | 200 OK |
| Successful profile retrieval | 200 OK |
| Student profile not found | 404 Not Found |
| Empty note submission | 400 Bad Request |
| Missing required `note` field | 422 Unprocessable Entity |

## Testing

Automated API tests are implemented using Pytest and HTTPX.

Run the test suite:

```bash
pytest -v
```

**Latest Automated Test Results:**

```text
5 passed, 0 failed, 1 warning
```

The automated tests cover:

- Profile creation and updates through API requests.
- Retrieval of existing student profiles.
- Handling non-existent student profiles.
- Validation of empty notes.
- Prevention of duplicate profile entries.

Additional manual API testing was performed through FastAPI Swagger UI.

## AI-Assisted Development

AI tools were used as development assistants during the implementation of this project.

AI assistance was used for:

- Understanding assessment requirements.
- Planning the FastAPI project structure.
- Reviewing implementation approaches.
- Identifying potential bugs and edge cases.
- Preparing automated API tests.

The development process and AI usage are documented in `AI_WORKFLOW.md`.

## License

This project was developed as part of the EduLens Founding Internship Program – Backend Engineer Intern Assessment.