# 🦷 Dental Appointment Management System

> **Status:** 🚧 Work in Progress | **Backend:** 30% Complete | **Frontend:** Not Started

An intelligent dental appointment management system powered by **FastAPI**, **PostgreSQL**, **LangGraph**, and **Grok-4 (xAI)**. The system combines a REST API backend with a conversational AI agent for natural language appointment management.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🏗️ Architecture

```
┌──────────────────┐
│  React Frontend  │  🚧 Coming Soon
└────────┬─────────┘
         │
         │ HTTP/REST
         ▼
┌─────────────────┐      ┌───────────────────┐
│   FastAPI       │◄─────┤  LangGraph Agent  │
│   REST API      │      │   (Grok-4 xAI)    │
│                 │      │                   │
│ • JWT Auth      │      │ • Supervisor      │
│ • Async DB      │      │ • Info Agent      │
│ • CRUD APIs     │      │ • Booking Agent   │
└────────┬────────┘      │ • Cancel Agent    │
         │                │ • Reschedule      │
         │ SQL            └───────────────────┘
         ▼
┌─────────────────┐
│   PostgreSQL    │
│   Database      │
└─────────────────┘
```

---

## ✨ Features

### ✅ Implemented
- 🗄️ **Database Models**: SQLAlchemy ORM with User, Doctor, Patient, Appointment, Specialization
- 🔐 **Authentication**: JWT token-based auth + Agent API key authentication
- 🔒 **Security**: Password hashing (bcrypt), token validation, secure dependencies
- 📋 **Pydantic Schemas**: Request/response validation for all entities
- ⚡ **Async Support**: Full async/await with AsyncSession for PostgreSQL
- 📝 **Documentation**: Comprehensive README with setup instructions

### 🚧 In Progress (Backend)
- 🛣️ **API Routes**: Authentication, appointments, doctors, patients endpoints
- 💼 **Business Logic**: Service layer for complex operations
- 🔧 **API Tools**: Refactor agent tools to call REST API instead of CSV
- 📦 **Data Migration**: Script to seed database from existing CSV data
- 🐳 **Docker Setup**: PostgreSQL container configuration

### 📅 Planned
- 🎨 **React Frontend**: Modern web UI with appointment booking
- 🧪 **Testing**: Unit & integration tests with pytest
- 🔄 **Real-time Updates**: WebSocket support for live appointment changes
- 📧 **Notifications**: Email/SMS reminders for appointments
- 📊 **Analytics**: Dashboard with booking statistics
- 🌍 **Deployment**: Production-ready Docker Compose + CI/CD

---

## 🚀 Current Status

| Component | Status | Progress |
|-----------|--------|----------|
| Database Models | ✅ Complete | 100% |
| Authentication System | ✅ Complete | 100% |
| Pydantic Schemas | ✅ Complete | 100% |
| API Routes | 🚧 In Progress | 20% |
| Agent API Integration | 🚧 In Progress | 0% |
| Data Migration | 📅 Planned | 0% |
| Docker Setup | 📅 Planned | 0% |
| Frontend | 📅 Planned | 0% |

---

## 📋 Prerequisites

- **Python 3.10+**
- **PostgreSQL 14+** (or Docker)
- **Git**

---

## 🛠️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/dental_agent_02.git
cd dental_agent_02
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create `.env` file in project root:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/dental_appointments

# Security - CHANGE THESE!
SECRET_KEY=your-secret-key-minimum-32-characters-long
AGENT_API_KEY=agent-api-key-change-in-production

# xAI API
XAI_API_KEY=xai-your-api-key-here
MODEL_NAME=grok-4
TEMPERATURE=0

# App Settings
DEBUG=True
```

### 5. Setup PostgreSQL

**Option A: Local Installation**
```bash
# Install PostgreSQL and create database
psql -U postgres
CREATE DATABASE dental_appointments;
```

**Option B: Docker (Coming Soon)**
```bash
docker-compose up -d
```

### 6. Initialize Database (Coming Soon)

```bash
python -m backend.init_db
```

---

## 📚 Project Structure

```
dental_agent_02/
│
├── backend/                    # 🚧 FastAPI Backend (In Progress)
│   ├── api/
│   │   └── v1/                # API version 1
│   │       ├── auth.py        # 🚧 Auth endpoints
│   │       ├── appointments.py # 🚧 Appointment CRUD
│   │       ├── doctors.py     # 🚧 Doctor management
│   │       └── patients.py    # 🚧 Patient management
│   │
│   ├── core/
│   │   ├── config.py          # ✅ Settings & environment
│   │   ├── security.py        # ✅ JWT & password hashing
│   │   └── dependencies.py    # ✅ Auth dependencies
│   │
│   ├── models/                # ✅ SQLAlchemy ORM models
│   │   ├── user.py            # ✅ User authentication
│   │   ├── doctor.py          # ✅ Doctor entity
│   │   ├── patient.py         # ✅ Patient entity
│   │   ├── appointment.py     # ✅ Appointment slots
│   │   └── specialization.py # ✅ Dental specialties
│   │
│   ├── schemas/               # ✅ Pydantic validation
│   │   ├── user.py            # ✅ User schemas
│   │   ├── appointment.py     # ✅ Appointment schemas
│   │   ├── doctor.py          # ✅ Doctor schemas
│   │   └── patient.py         # ✅ Patient schemas
│   │
│   ├── database.py            # ✅ Async DB connection
│   └── main.py                # 🚧 FastAPI app entry
│
├── dental_agent/              # ✅ LangGraph Agent (CSV-based)
│   ├── agents/                # Multi-agent system
│   │   ├── supervisor.py      # ✅ Router agent
│   │   ├── info_agent.py      # ✅ Query availability
│   │   ├── booking_agent.py   # ✅ Create appointments
│   │   ├── cancellation_agent.py # ✅ Cancel appointments
│   │   └── rescheduling_agent.py # ✅ Reschedule appointments
│   │
│   ├── tools/                 # 🚧 Agent tools (needs API refactor)
│   │   ├── csv_reader.py      # ✅ Current: CSV-based
│   │   └── csv_writer.py      # ✅ Current: CSV-based
│   │
│   ├── models/
│   │   └── state.py           # ✅ Agent state management
│   │
│   ├── workflows/
│   │   └── graph.py           # ✅ LangGraph workflow
│   │
│   └── config/
│       └── settings.py        # ✅ Agent configuration
│
├── doctor_availability.csv    # ✅ Current data source
├── main.py                    # ✅ Agent CLI entry point
├── requirements.txt           # 🚧 Needs update for FastAPI deps
├── .env.example               # 📅 Coming soon
└── README.md                  # This file
```

**Legend:**
- ✅ **Complete** - Implemented and tested
- 🚧 **In Progress** - Currently being developed
- 📅 **Planned** - Not started yet

---

## 🤖 Agent Demo (Current CSV Version)

The conversational agent currently works with CSV files. API integration coming soon!

```bash
python main.py
```

**Example Interaction:**
```
You: Show me available slots for an orthodontist on 5/10/2026
Agent: I found 5 available slots:
        1. Dr. Emily Johnson - 5/10/2026 9:00 AM
        2. Dr. Emily Johnson - 5/10/2026 10:30 AM
        ...

You: Book patient 1000082 with Emily Johnson at 9:00 AM
Agent: ✓ Appointment booked successfully!
```

---

## 🗄️ Database Schema

```sql
users
├── id (PK)
├── username (unique)
├── email (unique)
├── hashed_password
├── is_active
└── is_superuser

specializations
├── id (PK)
├── name (unique)
└── description

doctors
├── id (PK)
├── name
├── email
├── phone
└── specialization_id (FK → specializations)

patients
├── id (PK)
├── patient_id (unique, e.g., '1000082')
├── name
├── email
├── phone
└── date_of_birth

appointments
├── id (PK)
├── date_slot (datetime)
├── doctor_id (FK → doctors)
├── patient_id (FK → patients, nullable)
├── is_available (boolean)
└── notes

-- Indexes for performance
CREATE INDEX idx_appointments_doctor_date ON appointments(doctor_id, date_slot);
CREATE INDEX idx_appointments_available ON appointments(is_available, date_slot);
```

---

## 🔐 Authentication (Coming Soon)

### JWT Token Flow
```
1. POST /api/v1/auth/register → Create user
2. POST /api/v1/auth/login → Get JWT token
3. Use Bearer token in Authorization header for protected endpoints
```

### Agent API Key
```
X-API-Key: your-agent-api-key
```

---

## 🤝 Contributing

This project is under active development. Contributions are welcome!

### How to Contribute

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add some AmazingFeature'`)
4. **Push** to the branch (`git push origin feature/AmazingFeature`)
5. **Open** a Pull Request

### Development Guidelines

- Follow PEP 8 style guide
- Write docstrings for all functions
- Add type hints
- Update README if adding new features
- Test locally before submitting PR

---

## 📝 TODO / Roadmap

### Backend (Priority: HIGH)
- [ ] Complete FastAPI route implementations
- [ ] Add service layer for business logic
- [ ] Implement comprehensive error handling
- [ ] Create database migration script from CSV
- [ ] Write unit tests for API endpoints
- [ ] Add Docker Compose for PostgreSQL
- [ ] Set up Alembic for database migrations

### Agent Integration (Priority: HIGH)
- [ ] Refactor agent tools to use REST API
- [ ] Add API client authentication
- [ ] Update agent workflows for API calls
- [ ] Test end-to-end agent → API → database flow

### Frontend (Priority: MEDIUM)
- [ ] Design React component architecture
- [ ] Implement appointment booking UI
- [ ] Create doctor/patient management dashboard
- [ ] Add authentication pages (login/register)
- [ ] Integrate with backend API

### DevOps (Priority: MEDIUM)
- [ ] Production Docker Compose setup
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Environment-based configuration
- [ ] Logging and monitoring setup
- [ ] Database backup strategy

### Nice to Have
- [ ] Email/SMS notifications
- [ ] Calendar integration (Google Calendar, iCal)
- [ ] Multi-language support
- [ ] Mobile responsive design
- [ ] Admin dashboard with analytics

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **[LangGraph](https://github.com/langchain-ai/langgraph)** - Agent orchestration framework
- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern async web framework
- **[xAI Grok-4](https://x.ai/)** - Conversational AI model
- **[PostgreSQL](https://www.postgresql.org/)** - Reliable relational database
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - SQL toolkit and ORM

---

## 📧 Contact

For questions or collaboration:
- **GitHub Issues**: [Open an issue](https://github.com/yourusername/dental_agent_02/issues)
- **Email**: your-email@example.com

---

## 📊 Project Stats

![GitHub repo size](https://img.shields.io/github/repo-size/yourusername/dental_agent_02)
![GitHub last commit](https://img.shields.io/github/last-commit/yourusername/dental_agent_02)
![GitHub issues](https://img.shields.io/github/issues/yourusername/dental_agent_02)

---

**⚠️ Note:** This project is under active development. The backend API is being built incrementally. Check back for updates or contribute to speed up development!

**Built with ❤️ for modern dental practices**
