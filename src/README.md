# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- View active school announcements
- Manage announcements when signed in as a teacher or administrator

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| GET    | `/announcements`                                                  | Get active announcements available to all visitors                  |
| GET    | `/announcements/manage?username={username}`                       | Get all announcements for a signed-in user                          |
| POST   | `/announcements?username={username}`                              | Create an announcement for a signed-in user                         |
| PUT    | `/announcements/{id}?username={username}`                         | Update an announcement for a signed-in user                         |
| DELETE | `/announcements/{id}?username={username}`                         | Delete an announcement for a signed-in user                         |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

3. **Announcements** - Stored in MongoDB with:
   - Message
   - Optional start date
   - Required expiration date

Announcements are shown only from their start date (or immediately if it is blank) through their expiration date. The management endpoints require an existing signed-in teacher or administrator username.

All data is stored in MongoDB and persists between server restarts.
