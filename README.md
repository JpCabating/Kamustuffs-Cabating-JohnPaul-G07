# Kamustuffs

Kamustuffs is a web-based item borrowing and transaction management system that allows members to share, borrow, and manage items within a community.

## Project Information

- **Developer:** John Paul Cabating
- **Group:** G07
- **Project Deliverable:** PD3 – Hardening
- **Last Updated:** December 2, 2026

## Technology Stack

- Python
- Django
- PostgreSQL (Supabase)
- SQLite (Local Development and Testing)
- HTML, CSS, and JavaScript
- Git and GitHub

## Implemented Features

### Account Management

- User registration
- Login and logout
- Profile management
- Role-based dashboards
- Administrator and member roles

### Item Management

- Post, browse, search, and filter items
- Category-based item organization
- Edit and delete owned items
- Optional item image uploads
- Item availability tracking

### Borrowing and Transaction Management

- Submit borrowing requests
- Accept or decline requests
- Cancel eligible requests
- Confirm item pickup and return
- Track borrowing transaction history
- Administrator transaction monitoring

## PD3 Hardening Improvements

- Resolved the Supabase PostgreSQL connection issue.
- Corrected automatic administrator role assignment for superusers.
- Strengthened server-side form validation.
- Added database-level constraints.
- Enforced role-based access and record ownership.
- Restricted data modification operations to POST requests.
- Improved transaction consistency using atomic database operations.
- Added PostgreSQL record locking for concurrent transactions.
- Improved success and error messages.
- Optimized database queries using `select_related()`.
- Implemented custom 404 and 500 error pages.
- Added 20 automated tests.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/JpCabating/Kamustuffs-Cabating-JohnPaul-G07.git
cd Kamustuffs-Cabating-JohnPaul-G07
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```cmd
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

```env
SECRET_KEY=your-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

USE_SQLITE=False

DB_NAME=postgres
DB_USER=postgres.your-project-ref
DB_PASSWORD=your-database-password
DB_HOST=your-pooler-host.pooler.supabase.com
DB_PORT=5432
```

Replace the placeholder values with your own Supabase PostgreSQL credentials.

Set `USE_SQLITE=True` if you prefer local SQLite development.

Never commit the `.env` file or actual database credentials to GitHub.

### 5. Apply Database Migrations

```bash
python manage.py migrate
```

### 6. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Superusers are automatically assigned the administrator role.

### 7. Initialize Default Categories

```cmd
python manage.py shell -c "from items.models import Category; [Category.objects.get_or_create(name=name) for name in ['Electronics', 'Books', 'School Supplies', 'Sports Equipment', 'Tools', 'Others']]"
```

### 8. Run the Application

```bash
python manage.py runserver 8001 --noreload
```

Open the application at:

http://127.0.0.1:8001/

Restart the server after modifying Python files or environment variables.

## Automated Testing

The project contains 20 automated tests covering account management, item management, borrowing transactions, validation, and access control.

To run tests using an isolated SQLite test database, execute the following commands in Windows CMD:

```cmd
set USE_SQLITE=True
python manage.py test
set USE_SQLITE=
```

### Test Results

| Test Category | Tests | Result |
|---|---:|---|
| Account Management | 6 | Passed |
| Item Management and Security | 7 | Passed |
| Borrowing Transactions | 7 | Passed |
| Total | 20 | Passed |

All 20 automated tests passed successfully in 8.253 seconds during PD3 verification.

The tests were executed using SQLite. PostgreSQL-specific concurrent locking behavior is not covered by these test results.

## Security and Data Integrity

- Django authentication and password hashing
- Role-based authorization
- Record ownership verification
- Server-side form validation
- CSRF protection
- Environment-based secret configuration
- Database constraints
- Atomic borrowing transactions
- POST-only data modification
- Protected transaction history
- Custom error handling

For production environments, configure `DEBUG=False` and appropriate allowed hosts.

## Git Branching Workflow

The project follows a feature-branch workflow:

- `main` – Stable releases
- `develop` – Development and integration
- `feature/*` – Feature implementation
- `fix/*` – Bug fixes
- `hardening/*` – Security and reliability improvements
- `test/*` – Automated testing

Changes are integrated through GitHub pull requests.

## Documentation

For hosted deployment, see the [PD4 Render deployment runbook](docs/PD4-Render-Deployment.md).

Project deliverable reports are maintained in the `docs/` directory.

- PD2 – Core Feature Vertical Slice
- PD3 – Hardening Report

## Future Improvements

- Messaging and borrowing reminders
- Rating and trust management
- Additional integration and concurrency testing

These improvements are outside the current PD3 hardening scope.

## Project Status

PD3 focuses on improving the security, reliability, validation, and maintainability of the existing core features without introducing additional functionality.