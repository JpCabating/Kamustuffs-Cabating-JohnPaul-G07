# Kamustuffs

Kamustuffs is a web-based item borrowing and lending system designed for the CIT University community. It allows members to share items, manage borrowing requests, communicate through private messaging, and track borrowing transactions from request to return.

## Project Information

- **System Name:** Kamustuffs
- **Student:** Cabating, John Paul
- **Section:** G07
- **Course:** CSIT327 – Information Management 2
- **Increment:** Project Development 4 – Deployment and Final SRS
- **Institution:** CIT University

## Deployment and Repository

- **Live Website:** https://kamustuffs.onrender.com
- **GitHub Repository:** https://github.com/JpCabating/Kamustuffs-Cabating-JohnPaul-G07
- **Final SRS:** [Download Final SRS](docs/Kamustuffs-Cabating-JohnPaul-G07-SRS.pdf)

## Test Accounts

The following accounts are provided for academic evaluation and system demonstration.

| Role          | Username | Password      |
| ------------- | -------- | ------------- |
| Administrator | admin    | admin123      |
| Member 1      | student1 | membertesting |
| Member 2      | student2 | membertesting |

The two member accounts can be used to demonstrate item borrowing, lending, transaction tracking, and private messaging.

These accounts are intended for demonstration purposes only.

## System Features

### Standard Account Features

- Member registration
- User login and logout
- Role-based dashboards
- Profile viewing and editing
- Username editing
- Role-based access control

### Item Management

- Create item listings
- Edit and manage owned items
- Upload item photos
- Browse available items
- Search and filter items
- View item details and availability
- Item category management

### Core Feature: Borrowing and Transaction Tracking

- Submit borrowing requests
- Specify requested return dates
- Accept or decline incoming borrowing requests
- Cancel eligible borrowing requests
- Confirm item pickup
- Confirm item return
- Automatically update item availability
- View borrowing transaction history
- Monitor transactions through the administrator dashboard

### Private Messaging

- Private conversations between borrowers and item owners
- Conversations associated with borrowing requests
- Meetup location and schedule coordination
- Pickup and return coordination
- Message timestamps
- Unread message indicators
- Conversation history
- Participant-based access restrictions

### Security and System Hardening

- Server-side input validation
- Role-based authorization
- Item and transaction ownership verification
- CSRF protection
- Prevention of duplicate active borrowing requests
- Prevention of conflicting item reservations
- Database integrity constraints
- Secure password hashing
- Custom 403, 404, and 500 error pages
- Production environment configuration

## User Roles

### Administrator

- Access the administrator dashboard
- Manage item categories
- Monitor borrowing transactions
- View system statistics

### Member

- Register and manage an account
- Create and manage owned items
- Browse and search item listings
- Submit borrowing requests
- Manage incoming borrowing requests
- Confirm item pickup and return
- Communicate with borrowers or item owners
- View transaction history

## Technology Stack

| Component                  | Technology            |
| -------------------------- | --------------------- |
| Backend                    | Python, Django        |
| Frontend                   | HTML, CSS, JavaScript |
| Production Database        | Supabase PostgreSQL   |
| Local Development Database | SQLite                |
| Media Storage              | Supabase Storage      |
| Hosting Platform           | Render                |
| Production Server          | Gunicorn              |
| Static File Management     | WhiteNoise            |
| Version Control            | Git and GitHub        |

## System Architecture

The application follows a web-based client-server architecture.

```text
User Browser
     |
     | HTTPS
     |
Render Web Service
     |
Django + Gunicorn
     |
     +--- Supabase PostgreSQL
     |
     +--- Supabase Storage
```

Supabase PostgreSQL stores user accounts, item records, borrowing requests, conversations, and messages.

Supabase Storage provides persistent storage for uploaded item photos.

## Local Installation

### 1. Clone the Repository

```bash
git clone https://github.com/JpCabating/Kamustuffs-Cabating-JohnPaul-G07.git
cd Kamustuffs-Cabating-JohnPaul-G07
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

For isolated local development, configure the following:

```env
DEBUG=True
USE_SQLITE=True
```

Generate a Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Configure the generated secret key and remaining development settings in the local `.env` file.

Never commit the `.env` file or actual production credentials to GitHub.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

### 8. Create Default Item Categories

```bash
python manage.py shell -c "from items.models import Category; [Category.objects.get_or_create(name=name) for name in ['Electronics', 'Books', 'School Supplies', 'Sports Equipment', 'Tools', 'Others']]"
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open the application in a browser:

http://127.0.0.1:8000

## Production Deployment

Kamustuffs is hosted on Render using Supabase PostgreSQL as its production database and Supabase Storage for uploaded item photos.

The production application is deployed from the `main` branch of the GitHub repository.

### Deployment Steps

1. Create a Supabase project.
2. Configure the hosted PostgreSQL database connection.
3. Configure Supabase Storage for item photos.
4. Create a Render Web Service.
5. Connect the existing GitHub repository to Render.
6. Select the `main` branch as the deployment branch.
7. Configure the required production environment variables.
8. Install project dependencies.
9. Run Django production configuration checks.
10. Collect static files.
11. Apply database migrations to the hosted PostgreSQL database.
12. Start the Django application using Gunicorn.
13. Verify public HTTPS access.
14. Verify account features and the core borrowing workflow.
15. Verify private messaging and production database migrations during the final release.

### Production Environment Variables

| Variable                      | Description                     |
| ----------------------------- | ------------------------------- |
| KAMUSTUFFS_ENV                | Application environment         |
| DEBUG                         | Debug mode configuration        |
| SECRET_KEY                    | Secure Django secret key        |
| USE_SQLITE                    | Local SQLite database selection |
| ALLOWED_HOSTS                 | Allowed application domains     |
| CSRF_TRUSTED_ORIGINS          | Trusted HTTPS origins           |
| DB_HOST                       | PostgreSQL hostname             |
| DB_NAME                       | PostgreSQL database name        |
| DB_USER                       | PostgreSQL username             |
| DB_PASSWORD                   | PostgreSQL password             |
| DB_PORT                       | PostgreSQL port                 |
| SUPABASE_S3_ENDPOINT          | Supabase Storage endpoint       |
| SUPABASE_S3_REGION            | Storage region                  |
| SUPABASE_S3_BUCKET            | Storage bucket name             |
| SUPABASE_S3_ACCESS_KEY_ID     | Storage access key              |
| SUPABASE_S3_SECRET_ACCESS_KEY | Storage secret key              |

The production configuration uses:

```env
KAMUSTUFFS_ENV=production
DEBUG=False
USE_SQLITE=False
ALLOWED_HOSTS=kamustuffs.onrender.com
CSRF_TRUSTED_ORIGINS=https://kamustuffs.onrender.com
```

Actual production secrets and database credentials are configured securely through Render environment variables and are not included in the repository.

### Render Build Command

The standard build command is:

```bash
python -m pip install -r requirements.txt && python manage.py check --deploy && python manage.py collectstatic --noinput
```

For the controlled messaging release, the build command includes migration execution:

```bash
python -m pip install -r requirements.txt && python manage.py check --deploy && python manage.py collectstatic --noinput && python manage.py migrate --plan && python manage.py migrate --noinput
```

Database backup precautions and migration reviews are performed before production database changes.

### Render Start Command

```bash
gunicorn Kamustuffs.wsgi:application --bind "0.0.0.0:$PORT"
```

### Database Migrations

Django migrations are used to maintain database structure and integrity.

To inspect migration status:

```bash
python manage.py showmigrations
```

To review pending migrations:

```bash
python manage.py migrate --plan
```

To apply pending migrations:

```bash
python manage.py migrate --noinput
```

The messaging feature introduces the following migrations:

- `borrowing.0003_conversation_message`
- `borrowing.0004_backfill_conversations`

These migrations create the conversation and message tables and establish conversations for existing borrowing requests.

### Production Security

- Production debug mode is disabled.
- The application is accessible through HTTPS.
- Database connections use TLS.
- Production credentials are stored as environment variables.
- Gunicorn is used as the production application server.
- WhiteNoise serves collected static files.
- Uploaded item photos are stored in Supabase Storage.
- Custom error pages prevent exposure of Django debug information.

## Testing

### Django System Check

```bash
python manage.py check
```

### Migration Consistency Check

```bash
python manage.py makemigrations --check --dry-run
```

### Automated Tests

```bash
python manage.py test
```

### Production Configuration Check

```bash
python manage.py check --deploy
```

### Manual Testing

The following workflows are included in system testing:

- Account registration
- User authentication
- Profile editing
- Role-based access restrictions
- Item creation and management
- Item photo uploads
- Borrowing request submission
- Request acceptance and rejection
- Item pickup confirmation
- Item return confirmation
- Private messaging between members
- Unauthorized conversation access
- Invalid input handling
- Custom error pages

Private messaging has been manually tested locally using two separate member accounts.

Final production verification is performed through the deployed website.

## Git Branching Strategy

The project follows the required branching strategy for Project Development.

```text
Work Branch
     |
Pull Request
     |
  develop
     |
Pull Request
     |
    main
     |
Render Deployment
```

### Branch Naming Conventions

- `feature/<feature>` – New system functionality
- `fix/<issue>` – Bug fixes
- `enhancement/<task>` – System improvements
- `deploy/<task>` – Deployment and documentation

All changes are integrated through pull requests before deployment to the production environment.

## Project Development Increments

| Increment | Description                                             |
| --------- | ------------------------------------------------------- |
| PD1       | Standard account features                               |
| PD2       | Core borrowing feature and transaction tracking         |
| PD3       | Validation, security, reliability, and system hardening |
| PD4       | Production deployment and Final SRS                     |

Additional improvements include a redesigned user interface, username editing, persistent media storage, and private messaging.

## Project Documentation

Project documentation is available in the `docs/` directory.

The Final Software Requirements Specification can be accessed here:

[Kamustuffs Final SRS](docs/Kamustuffs-Cabating-JohnPaul-G07-SRS.pdf)

## Known Limitations

- Render free-tier services may sleep during periods of inactivity.
- The first page load may be slower when the hosting service resumes.
- Supabase free-tier database and storage limits apply.
- Scheduled database backups are not included in the current Supabase free plan.
- Private messaging is intended for borrowing-related communication rather than a general social messaging platform.

## Future Enhancements

The following features are proposed for future development:

- User ratings and reviews
- Automated borrowing reminders
- Additional notification features
- Enhanced reporting and analytics
- Improved user reputation and trust features

These features are not included in the current implemented system.

## Developer

**John Paul Cabating**

Bachelor of Science in Information Technology  
CIT University  
Section G07

Developed as an academic project for CSIT327 – Information Management 2.
