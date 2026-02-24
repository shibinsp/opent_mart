# Opent Marketplace Backend

A professional FastAPI backend for the Opent hyperlocal marketplace application.

## Features

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy 2.0** - SQL toolkit and ORM
- **Alembic** - Database migration tool
- **Pydantic** - Data validation using Python type hints
- **JWT Authentication** - Secure token-based authentication
- **PostgreSQL** - Primary database
- **Redis** - Caching and session storage
- **Docker** - Containerization support
- **Async Support** - Fully async database operations

## Project Structure

```
backend/
├── alembic/              # Database migrations
├── app/
│   ├── api/              # API routes/endpoints
│   │   ├── deps.py       # Dependencies (auth, db session)
│   │   └── v1/
│   │       ├── auth.py   # Authentication endpoints
│   │       └── users.py  # User endpoints
│   ├── core/             # Core functionality
│   │   ├── config.py     # Application settings
│   │   ├── logging.py    # Logging configuration
│   │   └── security.py   # JWT, password hashing
│   ├── db/               # Database
│   │   ├── base.py       # Database setup
│   │   └── session.py    # Database sessions
│   ├── models/           # SQLAlchemy models
│   │   └── user.py       # User model
│   ├── schemas/          # Pydantic schemas
│   │   ├── token.py      # Token schemas
│   │   └── user.py       # User schemas
│   ├── services/         # Business logic
│   │   └── user.py       # User service
│   ├── utils/            # Utility functions
│   └── main.py           # Application entry point
├── tests/                # Test files
├── docker-compose.yml    # Docker services
├── Dockerfile            # API container
├── requirements.txt      # Python dependencies
└── .env.example          # Environment variables template
```

## Quick Start

### Using Docker (Recommended)

1. Clone the repository and navigate to the backend directory
2. Copy the environment file:
   ```bash
   cp .env.example .env
   ```
3. Start the services:
   ```bash
   docker-compose up -d
   ```
4. The API will be available at `http://localhost:8000`
5. API documentation at `http://localhost:8000/docs`

### Local Development

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up PostgreSQL and create a database

4. Copy and configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. Run database migrations:
   ```bash
   alembic upgrade head
   ```

6. Start the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the server is running, you can access:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback one migration:
```bash
alembic downgrade -1
```

## Testing

Run tests with pytest:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app tests/
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | Opent Marketplace |
| `DEBUG` | Debug mode | false |
| `ENVIRONMENT` | Environment (development/staging/production) | development |
| `SECRET_KEY` | Secret key for JWT | - |
| `DATABASE_URL` | Async PostgreSQL URL | - |
| `DATABASE_URL_SYNC` | Sync PostgreSQL URL | - |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT access token expiry | 30 |
| `REFRESH_TOKEN_EXPIRE_DAYS` | JWT refresh token expiry | 7 |
| `ALLOWED_ORIGINS` | CORS allowed origins | - |

## License

Proprietary - Opent Marketplace
