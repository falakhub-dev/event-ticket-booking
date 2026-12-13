# EventEase – Event Ticket Booking System

EventEase is a full-stack event ticket booking application where users can discover upcoming events, search and filter events, book tickets, view their bookings, and cancel bookings. Administrators can create, update, delete events, and manage ticket availability.

## Features

### User Features
- User registration and login.
- JWT-based authentication.
- View upcoming events.
- Search and filter events by category and other criteria.
- Book tickets with quantity selection.
- View personal bookings.
- Cancel eligible bookings.
- View booking status and ticket details.

### Admin Features
- Admin-only dashboard.
- Create new events.
- View and manage events.
- Edit event details.
- Delete events.
- Add seats to existing events.

### Backend Features
- REST API built with FastAPI.
- SQLite database.
- SQLAlchemy ORM.
- JWT authentication and role-based authorization.
- Input validation using Pydantic.
- Business rule validation for bookings and cancellations.
- Automated backend tests using Pytest.

## Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- Tailwind CSS
- React Router
- Axios

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- Pydantic
- Pytest

## Project Structure

```text
event-ticket-booking/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── venv/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   └── services/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── prompts/
│   └── AI_CHAT_HISTORY.md
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd event-ticket-booking
```

### 2. Backend Setup

Open a terminal:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API Documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
```

Create a `.env` file inside the frontend folder:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL:

`http://localhost:5173`

## API Functionality

| Module | Functionality |
|---|---|
| Authentication | Register and Login |
| Events | Create, List, Update, Delete |
| Event Search | Search and Filter |
| Seat Management | Add Seats |
| Bookings | Book Tickets |
| My Bookings | View User Bookings |
| Cancellation | Cancel Eligible Bookings |

## Testing

Backend tests were executed using:

```powershell
python -m pytest
```

**Latest test report:**

| Result | Count |
|---|---:|
| Passed | 47 |
| Failed | 0 |
| Warnings | 9 |

All 47 backend tests passed. Nine warnings were reported during the test run.

## Manual Testing

The following functionality has been manually verified:

- User login and event dashboard loading.
- Event creation.
- Event editing.
- Event deletion.
- Adding seats to an event.
- Event listing and API responses.
- Date and time handling in the admin dashboard.

Other user-facing workflows should also be checked before final submission.

## Screenshots

Add screenshots of the following:

1. Registration page.
2. Login page.
3. Upcoming events dashboard.
4. Event search and filters.
5. Book tickets interface.
6. My Bookings page.
7. Booking cancellation.
8. Admin Dashboard.
9. Create/Edit Event.
10. Backend API documentation.
11. Pytest results.

Store screenshots in a `screenshots/` folder and link them here.

## AI Usage Reflection

AI tools were used as development assistance during the project.

They helped with:
- Understanding FastAPI and React concepts.
- Debugging API integration issues.
- Identifying authentication and authorization problems.
- Writing and improving automated tests.
- Understanding frontend and backend errors.
- Improving documentation and project organization.

All generated code and suggested changes were reviewed, tested, and integrated into the project. Development decisions and testing were performed as part of the implementation process.

The complete, unedited AI conversation history should be included in the `prompts/` folder as required by the assignment.

## Security Notes

- Do not commit passwords, JWT tokens, database credentials, or secret environment variables.
- Keep local `.env` files out of version control.
- Use appropriate environment variables for production deployment.

## Project Status

The backend automated test suite has passed 47 tests. The main admin event-management operations have also been manually verified.

---

**EventEase – Event Ticket Booking System**