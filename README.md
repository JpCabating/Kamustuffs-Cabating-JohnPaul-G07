# Kamustuffs

Kamustuffs is a web-based item borrowing and lending management system designed for students. It allows members to share items, submit borrowing requests, and track borrowing transactions through a centralized platform.

## Project Information

- **Developer:** Cabating, John Paul
- **Section:** G07
- **Institution:** Cebu Institute of Technology – University
- **Development Phase:** Project Development 2 (PD2)

## Implemented Features

### Member Features
- User registration and authentication
- Profile management
- Item posting, editing and deletion
- Item browsing, searching and category filtering
- Borrow request submission and cancellation
- Borrow request acceptance and rejection
- Item pickup and return confirmation
- Borrowing transaction tracking

### Administrator Features
- Administrative dashboard
- User and category management
- Item monitoring
- Borrowing transaction monitoring
- Dynamic statistics and data visualization

## Technology Stack

- Python
- Django
- HTML, CSS and JavaScript
- Chart.js
- SQLite
- PostgreSQL/Supabase configuration
- Git and GitHub

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/JpCabating/Kamustuffs-Cabating-JohnPaul-G07.git
cd Kamustuffs-Cabating-JohnPaul-G07
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

For local SQLite development, set:

```env
SECRET_KEY=your-local-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
USE_SQLITE=True
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
python manage.py shell
```

Inside the Django shell:

```python
from accounts.models import User
User.objects.filter(is_superuser=True).update(role=User.Role.ADMIN)
exit()
```

### 7. Run the development server

```bash
python manage.py runserver
```

Access the application at:

http://127.0.0.1:8000/

### 8. Initialize categories

Log in to the Django administration panel at:

http://127.0.0.1:8000/admin/

Create item categories before posting items.

## Database Configuration

The project includes PostgreSQL/Supabase configuration. However, external database connection attempts encountered connection timeouts during development.

SQLite is currently used as a functional local database workaround. Supabase connectivity remains an outstanding issue for future development.

## Git Branching Strategy

- `main` — Stable project version
- `develop` — Development and integration branch
- `feature/*` — Individual feature implementation branches

Features are integrated through pull requests before merging into the main branch.

## Documentation

The PD2 completion report is located in the `docs/` directory.

## Future Development

- Resolve Supabase connectivity
- Implement messaging
- Add borrowing reminders and notifications
- Implement user ratings and trust scores
- Improve the user interface and overall experience

## Project Status

PD2 core feature implementation completed using SQLite, with PostgreSQL/Supabase connectivity pending resolution.

Developed for academic purposes.
