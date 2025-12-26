# Simple Notes API

A RESTful API for managing personal notes with tagging functionality, built with Django and Django REST Framework.

## Features

- **User Authentication**: JWT-based authentication system
- **Notes Management**: Create, read, update, and delete personal notes
- **Tagging System**: Organize notes with custom tags
- **User Isolation**: Each user can only access their own notes and tags
- **RESTful Design**: Clean API endpoints following REST principles

## Tech Stack

- **Backend**: Django 6.0
- **API Framework**: Django REST Framework
- **Authentication**: JWT (JSON Web Tokens) via djangorestframework-simplejwt
- **Database**: SQLite (development)
- **Python Version**: 3.14

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd simple_notes_api
   ```

2. **Install dependencies**:
   ```bash
   pipenv install
   ```

3. **Activate the virtual environment**:
   ```bash
   pipenv shell
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (optional)**:
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

7. **Run Tests**:
    ```bash
    python manage.py test
    ```

The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### Authentication

- `POST /auth/register/` - Register a new user
- `POST /auth/login/` - Login and obtain JWT tokens
- `POST /auth/token/refresh/` - Refresh access token
- `GET /auth/profile/` - Get current user profile

### Tags

- `GET /api/tags/` - List all user tags
- `POST /api/tags/` - Create a new tag
- `GET /api/tags/{id}/` - Get specific tag details
- `PUT /api/tags/{id}/` - Update a tag
- `DELETE /api/tags/{id}/` - Delete a tag

### Notes

- `GET /api/notes/` - List all user notes
- `POST /api/notes/` - Create a new note
- `GET /api/notes/{id}/` - Get specific note details
- `PUT /api/notes/{id}/` - Update a note
- `DELETE /api/notes/{id}/` - Delete a note

## Authentication

The API uses JWT (JSON Web Token) authentication. Include the access token in the Authorization header:

```
Authorization: Bearer <your-access-token>
```

Tokens expire after 60 minutes. Use the refresh endpoint to get a new access token.

## Data Models

### User
- Standard Django User model

### Tag
- `name`: String (max 30 characters)
- `user`: Foreign key to User (ensures user isolation)

### Note
- `title`: String (max 100 characters, optional)
- `content`: Text field (optional)
- `tags`: Foreign key to Tag (optional)
- `user`: Foreign key to User (ensures user isolation)

## Usage Examples

### Register a new user
```bash
curl -X POST http://127.0.0.1:8000/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "email":"testuser@unemployed.com", "password": "testpass123"}'
```

### Login
```bash
curl -X POST http://127.0.0.1:8000/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

### Create a tag
```bash
curl -X POST http://127.0.0.1:8000/api/tags/ \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "work"}'
```

### Create a note
```bash
curl -X POST http://127.0.0.1:8000/api/notes/ \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Meeting Notes", "content": "Discuss project timeline", "tag_id": 1}'
```

### Database
The project uses SQLite for development. For production, consider using PostgreSQL or MySQL.
