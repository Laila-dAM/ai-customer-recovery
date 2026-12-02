# AI Customer Recovery

An AI-powered customer recovery and follow-up automation platform designed to help businesses recover lost leads, re-engage inactive customers, and improve customer relationships through personalized communication workflows.

**AI Customer Recovery** is a multi-tenant SaaS project focused on automating customer follow-ups, organizing conversations, and managing business recovery workflows through configurable automation rules and artificial intelligence.

The platform is being developed with a modular backend architecture, RESTful APIs, JWT authentication, role-based access control, and relational database management.

---

## Table of Contents

- [Overview](#overview)
- [Problem and Solution](#problem-and-solution)
- [Project Goals](#project-goals)
- [Development Status](#development-status)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Security and Privacy](#security-and-privacy)
- [Documentation](#documentation)
- [Roadmap](#roadmap)
- [Author](#author)

---

## Overview

Businesses frequently lose sales opportunities because potential customers stop responding, abandon negotiations, or do not complete a purchase or appointment.

AI Customer Recovery aims to address this problem by providing a centralized platform for managing leads, conversations, follow-ups, and automated customer recovery processes.

The platform is designed to identify opportunities that require attention and support businesses in maintaining consistent communication with their customers.

### Target Audience

The platform is designed for businesses that depend on customer interactions, sales, appointments, or recurring purchases.

Potential segments include:

- Healthcare and dental clinics.
- Beauty salons and aesthetics clinics.
- Gyms and fitness centers.
- Real estate agencies.
- Educational institutions.
- Restaurants and retail businesses.
- E-commerce businesses.
- Service providers.
- B2B companies.

The architecture is intended to support different business segments without being restricted to a single industry.

---

## Problem and Solution

### The Problem

Businesses frequently experience situations such as:

- Leads who stop responding after requesting information.
- Customers who receive quotes but never complete a purchase.
- Abandoned negotiations.
- Canceled appointments.
- Inactive customers who stop purchasing.
- Missed follow-ups due to manual processes.

These situations create lost opportunities and increase the workload of sales and customer service teams.

### The Proposed Solution

AI Customer Recovery aims to automate customer follow-up processes through configurable business rules, conversation tracking, and AI-assisted message generation.

**Conceptual workflow:**

```text
Customer Interaction
        |
        v
Conversation Recorded
        |
        v
Customer Stops Responding
        |
        v
Recovery Opportunity Identified
        |
        v
Configured Waiting Period
        |
        v
AI-Assisted Follow-up
        |
        v
Customer Receives Message
        |
        v
Customer Responds?
      /     \
    YES      NO
     |        |
     v        v
Continue   Next Follow-up
Service       |
              v
         End Automation
```

The company defines when automations can run, which customers qualify, and what actions should be performed.

---

## Project Goals

- Centralize lead and customer information.
- Organize customer conversations and interactions.
- Reduce repetitive manual follow-up tasks.
- Identify opportunities for customer recovery.
- Support personalized communication workflows.
- Manage configurable automation rules.
- Improve sales and customer service productivity.
- Provide a scalable foundation for multi-company operations.
- Enable future AI-powered customer engagement.

---

## Development Status

**Project stage:** Active Development

The current implementation focuses on the backend foundation and core business entities.

### Implemented

| Component                              | Status      |
| -------------------------------------- | ----------- |
| FastAPI backend                        | Implemented |
| Application configuration              | Implemented |
| Database connection                    | Implemented |
| User model                             | Implemented |
| Company model                          | Implemented |
| Multi-tenant company association       | Implemented |
| Company and administrator registration | Implemented |
| JWT authentication                     | Implemented |
| Role-based access control              | Implemented |
| Lead management API                    | Implemented |
| Conversation model                     | Implemented |
| Message model                          | Implemented |
| Conversation and message endpoints     | Implemented |
| Automation model                       | Implemented |
| Follow-up model                        | Implemented |
| Automation CRUD endpoints              | Implemented |
| Health check endpoint                  | Implemented |

### Planned

| Component                           | Status  |
| ----------------------------------- | ------- |
| AI-powered message generation       | Planned |
| Automated lead inactivity detection | Planned |
| Follow-up scheduling                | Planned |
| Automatic message delivery          | Planned |
| WhatsApp integration                | Planned |
| Email integration                   | Planned |
| Customer response detection         | Planned |
| Automatic follow-up cancellation    | Planned |
| Human intervention and handoff      | Planned |
| Dashboard and analytics             | Planned |
| Frontend application                | Planned |

---

## Features

### 1. Company Management

Provides the foundation for registering and managing businesses within the platform.

Current capabilities:

- Company registration.
- Company model and database persistence.
- Association between users and companies.
- Administrator registration.

### 2. Authentication and Authorization

Provides authenticated access and role-based permissions.

Current capabilities:

- JWT-based authentication.
- User authentication.
- Password hashing.
- Role-based access control.
- Protected application resources.

### 3. Lead Management

Provides an API for organizing potential customers and their information.

Current capabilities:

- Lead data model.
- Lead registration and management endpoints.
- Company association.

### 4. Conversation Management

Provides the foundation for recording interactions between businesses and customers.

Current capabilities:

- Conversation model.
- Message model.
- Conversation endpoints.
- Message endpoints.

### 5. Automation Management

Provides the foundation for configuring customer recovery workflows.

Current capabilities:

- Automation model.
- Automation creation.
- Automation listing.
- Automation retrieval and updates.
- Automation deletion.
- Company association.

### 6. Follow-up Management

Provides the data model for organizing customer follow-up activities.

Current capabilities:

- Follow-up model.
- Database representation of follow-up records.

### 7. Health Monitoring

Provides an endpoint for checking API availability.

---

## Technology Stack

### Backend

| Technology        | Purpose                         |
| ----------------- | ------------------------------- |
| Python            | Main programming language       |
| FastAPI           | REST API framework              |
| SQLAlchemy        | ORM and database operations     |
| Pydantic          | Data validation and settings    |
| Pydantic Settings | Environment configuration       |
| Uvicorn           | ASGI application server         |
| PyJWT             | JWT authentication              |
| pwdlib            | Password hashing                |
| Argon2            | Password hashing algorithm      |
| Alembic           | Database migration management   |
| python-dotenv     | Environment variable management |

### Database

| Technology     | Purpose                              |
| -------------- | ------------------------------------ |
| SQLite         | Default development database         |
| SQLAlchemy ORM | Database abstraction and persistence |

The database configuration supports different database connection URLs, allowing the project to evolve beyond its default SQLite development setup.

### Development Tools

- Git and GitHub
- Visual Studio Code
- Postman
- Python virtual environments

---

## Architecture

The project follows a modular backend architecture using FastAPI and a RESTful API approach.

The application separates configuration, routing, data models, authentication, and database operations.

### High-Level Architecture

```mermaid
flowchart TD
    A[Business / Client] --> B[API Requests]
    B --> C[FastAPI Backend]

    C --> D[Authentication]
    D --> E[Authorization - RBAC]

    E --> F[Application Modules]

    F --> G[Companies]
    F --> H[Users]
    F --> I[Leads]
    F --> J[Conversations]
    F --> K[Messages]
    F --> L[Automations]
    F --> M[Follow-ups]

    G --> N[SQLAlchemy ORM]
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N

    N --> O[(Database)]

    P[Future AI Services] -.-> F
    Q[Future Scheduler] -.-> F
    R[Future Communication Integrations] -.-> F
```

### Multi-Tenant Architecture

The platform is designed to support multiple companies within the same application.

Each company has its own associated users and business information.

The multi-tenant foundation uses company associations to organize data and support company-level access restrictions.

**Conceptual structure:**

```text
             AI CUSTOMER RECOVERY
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Company A    Company B    Company C
          |            |            |
          v            v            v
        Users        Users        Users
        Leads        Leads        Leads
        Data A       Data B       Data C
```

The objective is to prevent unauthorized access to information belonging to other companies.

---

## Project Structure

```text
ai-customer-recovery/
│
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   │
│   │   ├── routes/
│   │   │   ├── health/
│   │   │   ├── auth/
│   │   │   │   └── register/
│   │   │   ├── leads/
│   │   │   ├── conversations/
│   │   │   └── automations/
│   │   │
│   │   └── ...
│   │
│   ├── main.py
│   └── requirements.txt
│
├── docs/
│   ├── 01-visao-do-produto.md
│   ├── 02-problema.md
│   ├── 03-publico-alvo.md
│   ├── 04-requisitos.md
│   └── 05-mvp.md
│
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

---

## Getting Started

### Prerequisites

Make sure you have installed:

- Python 3.10 or later.
- pip.
- Git.

### 1. Clone the Repository

```bash
git clone https://github.com/Laila-dAM/ai-customer-recovery.git
```

Navigate to the project directory:

```bash
cd ai-customer-recovery
```

### 2. Access the Backend

```bash
cd backend
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file inside the `backend/` directory.

Configure the required variables as described in the next section.

### 6. Start the Application

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

---

## Environment Variables

The backend uses Pydantic Settings to load application configuration from environment variables.

Create a `.env` file inside `backend/`:

```env
APP_NAME="AI Customer Recovery"
APP_VERSION="0.1.0"
DEBUG=true

DATABASE_URL="sqlite:///./ai_customer_recovery.db"

SECRET_KEY="replace_with_a_secure_secret_of_at_least_32_characters"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use a secure secret key and adjust the database connection according to your environment.

**Important:** Never commit `.env` files, passwords, tokens, or API credentials to GitHub.

---

## Running the Application

From the `backend/` directory:

```bash
uvicorn main:app --reload
```

### Available URLs

| URL                            | Description                       |
| ------------------------------ | --------------------------------- |
| `http://127.0.0.1:8000/`       | API root                          |
| `http://127.0.0.1:8000/health` | Health check                      |
| `http://127.0.0.1:8000/docs`   | Interactive Swagger documentation |
| `http://127.0.0.1:8000/redoc`  | ReDoc API documentation           |

### Health Check

Send a GET request to:

```http
GET /health
```

This endpoint allows clients and monitoring tools to check API availability.

---

## API Documentation

The application exposes RESTful endpoints for managing companies, users, leads, conversations, messages, and automations.

The interactive API documentation is available through Swagger UI:

```text
http://127.0.0.1:8000/docs
```

The endpoint definitions and request/response schemas should be consulted there for the current implementation.

---

## Testing

Automated testing is part of the project's development roadmap.

The repository's documented development history establishes the implementation of core API features, but does not currently establish a completed automated test suite.

Planned test coverage includes:

- User registration and authentication.
- JWT validation.
- Role-based authorization.
- Company-level data isolation.
- Lead creation and management.
- Conversation and message operations.
- Automation CRUD operations.
- Follow-up management.
- Input validation and error handling.

---

## Security and Privacy

Security is considered an important part of the platform's architecture.

Current security-related mechanisms include:

- JWT-based authentication.
- Password hashing using Argon2.
- Role-based access control.
- Environment-based secret management.
- Company associations for multi-tenant data organization.

Future development should strengthen:

- Company-level authorization checks across all resources.
- Data isolation testing.
- Secure message handling.
- Audit logging.
- Data retention policies.
- Consent management.
- Protection of personal information.
- LGPD compliance requirements.

The project is under development and should not be used to process real customer information in an unverified production environment.

---

## Documentation

The `docs/` directory contains the initial product documentation.

| Document                                           | Description                                   |
| -------------------------------------------------- | --------------------------------------------- |
| [01 - Product Vision](docs/01-visao-do-produto.md) | Product purpose, vision, and objectives       |
| [02 - Problem](docs/02-problema.md)                | Business problem and identified opportunities |
| [03 - Target Audience](docs/03-publico-alvo.md)    | Target customers and business segments        |
| [04 - Requirements](docs/04-requisitos.md)         | Initial system requirements                   |
| [05 - MVP](docs/05-mvp.md)                         | Minimum viable product scope                  |

---

## Roadmap

The following items represent planned development directions.

### Backend

- [x] Initialize FastAPI application.
- [x] Configure application settings.
- [x] Establish database connection.
- [x] Create user and company models.
- [x] Implement company and administrator registration.
- [x] Implement JWT authentication.
- [x] Implement role-based access control.
- [x] Implement lead management API.
- [x] Implement conversation and message models.
- [x] Implement conversation and message endpoints.
- [x] Implement automation and follow-up models.
- [x] Implement automation CRUD endpoints.
- [ ] Expand automated test coverage.
- [ ] Strengthen tenant isolation across all resources.

### AI and Automation

- [ ] Integrate an AI model.
- [ ] Develop contextual message generation.
- [ ] Implement customer inactivity detection.
- [ ] Implement configurable follow-up scheduling.
- [ ] Develop automated follow-up workflows.
- [ ] Implement customer response detection.
- [ ] Cancel pending follow-ups when customers respond.
- [ ] Add human intervention workflows.

### Integrations

- [ ] Integrate WhatsApp.
- [ ] Integrate email communication.
- [ ] Implement webhook handling.
- [ ] Develop a channel-independent messaging layer.

### Frontend

- [ ] Develop authentication interface.
- [ ] Create dashboard.
- [ ] Develop lead management interface.
- [ ] Develop conversation management.
- [ ] Create automation configuration interface.
- [ ] Implement follow-up history.
- [ ] Develop analytics and reporting.

### Deployment and Infrastructure

- [ ] Configure Docker.
- [ ] Prepare production database.
- [ ] Configure deployment environment.
- [ ] Implement logging and monitoring.
- [ ] Configure CI/CD pipelines.
- [ ] Perform security and integration testing.

---

## Expected Results

The long-term goal is to provide businesses with a platform capable of transforming missed customer opportunities into structured recovery workflows.

The intended process is:

```text
IDENTIFY
   |
   v
ANALYZE
   |
   v
AUTOMATE
   |
   v
FOLLOW UP
   |
   v
RECOVER
   |
   v
MEASURE RESULTS
```

By combining automation rules, customer interaction history, and AI-assisted communication, the platform aims to reduce manual work and improve customer engagement.

---

## Author

**Laila de Araújo Mota**

Computer Science Student | Junior Software Developer

Interested in Backend Development, Artificial Intelligence, Software Engineering, and SaaS applications.

- **GitHub:** [@Laila-dAM](https://github.com/Laila-dAM)
- **LinkedIn:** [Laila Mota](https://www.linkedin.com/in/laila-mota-674564314/)

---

\<p align="center">   Developed as an independent software engineering project. \</p>

\<p align="center">   \<strong>AI Customer Recovery — Identify. Automate. Recover.\</strong> \</p>

<p align="center">
  ૮ ˙Ⱉ˙ ა bunxie.zip
</p>
