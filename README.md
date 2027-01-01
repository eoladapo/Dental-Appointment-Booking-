# 🦷 Dental Appointment Management System

> **Status:** 🚧 Backend 85% Complete | Agent Integration Complete | Frontend Not Started

An intelligent dental appointment management system powered by **FastAPI**, **PostgreSQL**, **LangGraph**, and **Grok-4 (xAI)**. The system combines a REST API backend with a conversational AI agent for natural language appointment management.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🏗️ Architecture

```
┌──────────────────┐
│  React Frontend  │  📅 Coming Soon
└────────┬─────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐      ┌───────────────────┐
│   FastAPI       │◄─────┤  LangGraph Agent  │
│   REST API      │      │   (Grok-4 xAI)    │
│                 │      │                   │
│ • JWT Auth      │      │ • Supervisor      │
│ • OTP Auth      │      │ • Info Agent      │
│ • API Key Auth  │      │ • Booking Agent   │
│ • Email Service │      │ • Cancel Agent    │
│ • CRUD APIs     │      │ • Reschedule      │
└────────┬────────┘      └───────────────────┘
         │ SQLAlchemy ORM
         ▼
┌─────────────────┐
│   PostgreSQL    │
│   Database      │
└─────────────────┘
```

### Integration Flow

```
User Request → LangGraph Agent → HTTP Client → FastAPI Backend → PostgreSQL
                    ↓                              ↓
              Natural Language               REST API + Auth
              Understanding                  Business Logic
```

---

## ✨ Features

### ✅ Implemented Backend (85%)
- 🗄️ **Database Models**: User, Doctor, Patient, Appointment, Specialization, LoginOTP
- 🔐 **Multi-tier Authentication**:
  - Admin: Username/password with JWT tokens
  - Doctor: Passwordless email OTP (SendGrid integration)
  - Agent: API key authentication
- 📧 **Email Service**: SendGrid with SMTP fallback
- 📋 **Pydantic Schemas**: Full validation for all entities
- ⚡ **Async Support**: AsyncSession with asyncpg driver
- 🛣️ **REST API Routes**:
  - `/api/v1/auth/` - Admin authentication
  - `/api/v1/auth/doctor/` - Doctor OTP authentication
  - `/api/v1/appointments/` - Full CRUD operations
  - `/api/v1/doctors/` - Doctor management + dashboard
  - `/api/v1/patients/` - Patient management
- 👨‍⚕️ **Doctor Dashboard**: Profile management, appointment viewing
- 📦 **Data Migration**: CSV to PostgreSQL migration script
- 📚 **API Documentation**: Auto-generated Swagger UI

### ✅ Implemented Agent Integration (100%)
- 🔌 **HTTP Client**: `api_client.py` for backend communication
- 🛠️ **API Tools**: 7 LangChain tools refactored to use REST API:
  - `get_available_slots()` - Query open appointments
  - `get_patient_appointments()` - View patient bookings
  - `check_slot_availability()` - Verify slot status
  - `list_doctors_by_specialization()` - Find doctors
  - `book_appointment()` - Create appointment
  - `cancel_appointment()` - Cancel booking
  - `reschedule_appointment()` - Change appointment time
- 🤖 **Multi-Agent System**: Supervisor routes to specialized agents
- 🔒 **Secure Integration**: API key authentication for all requests

### 📅 Planned
- 🎨 **React Frontend**: Modern web UI with booking interface
- 🔄 **Real-time Updates**: WebSocket support for live changes
- 📊 **Analytics Dashboard**: Booking statistics and insights
- 🐳 **Docker Compose**: One-command deployment
- 🧪 **Testing**: Pytest suite for API and agent
- 🌍 **Production Deployment**: CI/CD pipeline

---

## 🚀 Current Status

| Component | Status | Progress |
|-----------|--------|----------|
| Database Models | ✅ Complete | 100% |
| Authentication System | ✅ Complete | 100% |
| Email OTP Service | ✅ Complete | 100% |
| API Routes | ✅ Complete | 100% |
| Doctor Dashboard API | ✅ Complete | 100% |
| Agent API Integration | ✅ Complete | 100% |
| Data Migration Script | ✅ Complete | 100% |
| Documentation | ✅ Complete | 100% |
| Frontend | 📅 Planned | 0% |
| Docker Setup | 📅 Planned | 0% |

---

## 📋 Prerequisites

- **Python 3.10+**
- **PostgreSQL 14+**
- **xAI API Key** (for Grok-4)
- **SendGrid API Key** (optional, for email OTP)

---

## 🛠️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/eoladapo/Dental-Appointment-Booking-.git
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

### 5. Setup PostgreSQL

**Option A: Local Installation**
```bash
# Install PostgreSQL
# Windows: Download from https://www.postgresql.org/download/windows/
# Mac: brew install postgresql
# Linux: sudo apt install postgresql

# Create database
psql -U postgres
CREATE DATABASE dental_appointments;
\q
```

### 6. Initialize Database

```bash
python backend/init_db.py
```

This creates:
- All database tables
- Admin user (username: `admin`, password: `admin123`)
- Sample doctors and specializations
- Migrates existing CSV data to database

---

## 🚀 Usage

### Start Backend Server

```bash
# Terminal 1
uvicorn backend.main:app --reload
```

Backend available at:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Run Agent

```bash
# Terminal 2
python main.py
```

**Example Interaction:**
```
You: Show me available orthodontist appointments

Agent: I found available slots with orthodontists:
       1. Dr. Emily Johnson - 5/10/2026 9:00 AM
       2. Dr. Emily Johnson - 5/10/2026 10:00 AM
       3. Dr. Sarah Wilson - 5/10/2026 11:00 AM
       ...

You: Book patient 1 with Dr. Emily Johnson at 9:00 AM on 5/10/2026

Agent: Checking availability...
       ✓ Slot is available!
       ✓ Appointment booked successfully!
       
       Booking Details:
       - Patient: 1
       - Doctor: Dr. Emily Johnson (Orthodontist)
       - Date/Time: 5/10/2026 9:00 AM
       - Status: Scheduled

You: Show my appointments

Agent: You have 1 scheduled appointment:
       1. Dr. Emily Johnson (Orthodontist)
          Date: 5/10/2026 at 9:00 AM
          Status: Scheduled
```

### Generate Secure Keys

```bash
# Secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# API key
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Database Migrations

```bash
# Reset database (⚠️ deletes all data)
python backend/init_db.py
```

### Testing

```bash
# Test API endpoints
curl -X GET http://localhost:8000/api/v1/doctors/ \
  -H "X-API-Key: agent-api-key-change-this-in-production"

# Test agent tools
python test_agent_tools.py
```


## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **LangGraph** - Agent workflow orchestration
- **xAI Grok-4** - Conversational AI model
- **SendGrid** - Email delivery service
- **PostgreSQL** - Reliable database

---

## 📞 Support

For issues and questions:
- 📝 [Open an issue](https://github.com/eoladapo/Dental-Appointment-Booking-/issues)
- 📧 Email: oladapoelijah49@gmail.com
- 📖 [Documentation](docs/)

---

**Made with ❤️ for better dental care management**
