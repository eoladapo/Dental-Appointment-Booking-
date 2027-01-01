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

### 4. Configure Environment

Copy `.env.example` to `.env` and update:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/dental_appointments

# Security - CHANGE THESE IN PRODUCTION!
SECRET_KEY=your-secret-key-minimum-32-characters-long
AGENT_API_KEY=agent-api-key-change-this-in-production

# xAI API
XAI_API_KEY=xai-your-api-key-here
MODEL_NAME=grok-4
TEMPERATURE=0

# Backend API (for agent tools)
API_BASE_URL=http://localhost:8000/api/v1

# Email Service (optional)
EMAIL_ENABLED=true
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=your-sendgrid-api-key
FROM_EMAIL=noreply@yourdomain.com
FROM_NAME=Dental Appointments

# App Settings
DEBUG=True
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:5173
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

---

## 📚 API Endpoints

### Authentication

#### Admin Login (JWT)
```bash
POST /api/v1/auth/login
Body: {"username": "admin", "password": "admin123"}
Response: {"access_token": "...", "token_type": "bearer"}
```

#### Doctor OTP Request
```bash
POST /api/v1/auth/doctor/request-otp
Body: {"email": "doctor@example.com"}
Response: {"success": true, "message": "OTP sent to your email"}
```

#### Doctor OTP Verify
```bash
POST /api/v1/auth/doctor/verify-otp
Body: {"email": "doctor@example.com", "otp_code": "123456"}
Response: {"access_token": "...", "token_type": "bearer"}
```

### Doctors

```bash
GET    /api/v1/doctors/                    # List all doctors
GET    /api/v1/doctors/{id}                # Get doctor by ID
GET    /api/v1/doctors/specialization/{name} # Filter by specialization
GET    /api/v1/doctors/me/profile          # Get current doctor profile (auth)
PUT    /api/v1/doctors/me/profile          # Update profile (auth)
GET    /api/v1/doctors/me/appointments     # View my appointments (auth)
```

### Patients

```bash
GET    /api/v1/patients/               # List all patients
POST   /api/v1/patients/               # Create patient
GET    /api/v1/patients/{id}           # Get patient by ID
GET    /api/v1/patients/search/{query} # Search patients
```

### Appointments

```bash
GET    /api/v1/appointments/           # List appointments (with filters)
POST   /api/v1/appointments/           # Create appointment
GET    /api/v1/appointments/{id}       # Get appointment by ID
PUT    /api/v1/appointments/{id}       # Update appointment
DELETE /api/v1/appointments/{id}       # Delete appointment
```

**Filters:** `?status=scheduled&doctor_id=1&patient_id=5&skip=0&limit=20`

---

## 🗄️ Database Schema

```sql
users                          specializations
├── id (PK)                   ├── id (PK)
├── username (unique)         ├── name (unique)
├── email (unique)            └── description
├── hashed_password           
├── is_active                 doctors
└── is_superuser              ├── id (PK)
                              ├── name
login_otp                     ├── email (unique)
├── id (PK)                   ├── phone
├── doctor_id (FK)            ├── specialization_id (FK)
├── otp_code                  ├── is_active
├── expires_at                ├── email_verified
├── is_used                   └── last_login
└── created_at                
                              patients
appointments                  ├── id (PK)
├── id (PK)                   ├── name
├── date                      ├── email (unique)
├── time                      ├── phone
├── doctor_id (FK)            └── date_of_birth
├── patient_id (FK)           
├── status                    
├── notes                     
├── created_at                
└── updated_at                
```

**Indexes:**
- `idx_appointments_doctor_date` on (doctor_id, date)
- `idx_appointments_status` on (status, date)
- `idx_appointments_patient` on (patient_id, date)

---

## 🔐 Authentication

### Admin Authentication (JWT)
1. Login with username/password
2. Receive JWT token (30 min expiry by default)
3. Include in requests: `Authorization: Bearer <token>`

### Doctor Authentication (OTP)
1. Request OTP code via email
2. Verify code (5 min expiry, 3 requests/hour limit)
3. Receive JWT token (7 days expiry)
4. Include in requests: `Authorization: Bearer <token>`

### Agent Authentication (API Key)
1. Set `AGENT_API_KEY` in `.env`
2. Include in requests: `X-API-Key: <key>`
3. No expiry, used for agent-to-backend communication

---

## 📖 Documentation

- **[SendGrid Setup Guide](docs/SENDGRID_SETUP.md)** - Email service configuration
- **[Doctor API Testing](docs/DOCTOR_API_TESTING.md)** - Test doctor dashboard endpoints
- **[Agent Migration Guide](docs/AGENT_MIGRATION.md)** - CSV to API migration details
- **[Integration Testing](docs/INTEGRATION_TESTING.md)** - End-to-end testing guide
- **[Swagger UI](http://localhost:8000/docs)** - Interactive API documentation (when running)

---

## 🛠️ Development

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

---

## 🎯 Roadmap

### Phase 1: Backend (✅ 85% Complete)
- [x] Database models and relationships
- [x] JWT authentication system
- [x] Email OTP authentication
- [x] REST API endpoints
- [x] Doctor dashboard API
- [x] SendGrid email integration
- [x] API documentation
- [ ] Unit tests for API
- [ ] Admin dashboard endpoints

### Phase 2: Agent Integration (✅ 100% Complete)
- [x] HTTP client for backend
- [x] Refactor tools to use API
- [x] Update all agents (booking, cancel, reschedule, info)
- [x] API key authentication
- [x] Migration documentation
- [x] Integration testing guide

### Phase 3: Frontend (📅 Planned)
- [ ] React setup with Vite
- [ ] Doctor dashboard (OTP login, view appointments)
- [ ] Admin dashboard (manage doctors, view stats)
- [ ] Patient booking interface (via agent)
- [ ] Responsive design

### Phase 4: Production (📅 Planned)
- [ ] Docker Compose setup
- [ ] Pytest test suite
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Environment-specific configs
- [ ] Cloud deployment (AWS/GCP/Azure)

---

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
- 📧 Email: support@example.com
- 📖 [Documentation](docs/)

---

**Made with ❤️ for better dental care management**
