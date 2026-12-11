# ShopSphere — E-Commerce Backend System

A production-deployed e-commerce backend built with **Python, FastAPI, PostgreSQL, Redis, and Docker**. ShopSphere provides secure authentication, role-based authorization, product management, shopping cart operations, order processing, and background task handling.

## Live Demo

- **API Documentation:** [https://shopsphere-api-v6to.onrender.com/docs](https://shopsphere-api-v6to.onrender.com/docs)
- **API Health:** [https://shopsphere-api-v6to.onrender.com/health](https://shopsphere-api-v6to.onrender.com/health)
- **GitHub Repository:** [https://github.com/Ni735h/ShopSphere](https://github.com/Ni735h/ShopSphere)

## Features

- **Authentication:** User registration and login using JWT access tokens.
- **Password Security:** Secure password hashing.
- **Role-Based Access Control:** Separate customer and admin permissions.
- **Product Management:** Create, retrieve, update, and delete products.
- **Shopping Cart:** Add, update, view, and remove cart items.
- **Order Management:** Checkout, order history, and order status management.
- **Inventory Management:** Stock validation, deduction, and restoration on cancellation.
- **Redis Caching:** Cache product listings to reduce repeated database queries.
- **Background Tasks:** Celery-based order tasks, tested locally.
- **Database:** PostgreSQL with SQLAlchemy ORM.
- **Automated Testing:** Pytest test suite with approximately 86% coverage.
- **CI/CD:** GitHub Actions workflow for automated testing.
- **Containerization:** Docker and Docker Compose.

## Technology Stack

| Category          | Technologies              |
| ----------------- | ------------------------- |
| Language          | Python                    |
| Backend Framework | FastAPI                   |
| Database          | PostgreSQL                |
| ORM               | SQLAlchemy                |
| Authentication    | JWT, OAuth2               |
| Password Hashing  | pwdlib, Argon2            |
| Caching           | Redis                     |
| Background Tasks  | Celery                    |
| Containerization  | Docker, Docker Compose    |
| Testing           | Pytest, HTTPX, pytest-cov |
| CI/CD             | GitHub Actions            |
| Deployment        | Render                    |
| Version Control   | Git, GitHub               |

## Architecture

```text
             Client / Swagger UI
                     |
                     v
                FastAPI API
                     |
          +----------+----------+
          |          |          |
          v          v          v
      PostgreSQL   Redis     JWT Auth
          |
          v
     Order Processing
          |
          v
    Celery Background Tasks
       (Locally tested)
```

## API Modules

| Module         | Functionality                            |
| -------------- | ---------------------------------------- |
| Authentication | Register, login, current user            |
| Admin          | Admin dashboard and protected operations |
| Products       | Product CRUD operations                  |
| Cart           | Shopping cart management                 |
| Orders         | Checkout, order history, order status    |

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Ni735h/ShopSphere.git
cd ShopSphere
```

### 2. Configure environment variables

Create a `.env` file in the project root.

Configure your PostgreSQL, Redis, and secret-key settings using the variable names in `.env.example`.

### 3. Start Docker services

```bash
docker compose up -d --build
```

This starts the PostgreSQL database, Redis, FastAPI backend, and Celery worker.

### 4. Open API documentation

```text
http://localhost:8000/docs
```

### 5. Stop services

```bash
docker compose down
```

## Testing

Run tests from the backend directory:

```bash
cd backend
pytest -v --cov=app --cov-report=term-missing
```

**Latest recorded test result:** 22 tests passed with approximately 86% code coverage.

## Deployment

The FastAPI application is deployed on Render and uses a hosted PostgreSQL database and Redis service.

Celery background task execution has been tested using the local Docker environment. A separate production Celery worker has not been deployed.

## Key Engineering Concepts

- Secure password hashing and JWT authentication.
- Role-based access control.
- Database relationships and transaction management.
- Inventory consistency during order checkout.
- Redis caching and cache invalidation.
- Background task processing using Celery.
- Docker-based multi-service architecture.
- Automated testing and continuous integration.

## Author

**Nitesh Kanojiya**

GitHub: [https://github.com/Ni735h](https://github.com/Ni735h)

---

*ShopSphere is a portfolio project demonstrating practical Python backend development and software engineering concepts.*
