# 🦷 Dental Appointment Management System

> Full-stack dental appointment management with AI-powered conversational booking

An intelligent dental appointment system combining **FastAPI backend** with **PostgreSQL database** and **LangGraph AI agent**, plus a **React frontend** (coming soon).

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)](https://www.postgresql.org/)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📁 Project Structure

```
dental_agent_02/
│
├── backend/                      # 🐍 Python FastAPI Backend
│   ├── api/                      # REST API endpoints
│   ├── models/                   # Database models (SQLAlchemy)
│   ├── schemas/                  # Pydantic validation
│   ├── dental_agent/             # LangGraph AI agent
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Backend environment variables
│   └── main.py                   # FastAPI application
│
├── frontend/                     # ⚛️ React Frontend (Coming Soon)
│   ├── src/                      # React components
│   ├── package.json              # Node dependencies
│   └── .env                      # Frontend environment variables
│
├── docs/                         # 📚 Documentation
├── doctor_availability.csv       # Legacy data (for migration)
└── README.md                     # This file
```

---

## 🚀 Quick Start

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your credentials

# 5. Initialize database
python init_db.py

# 6. Start server
uvicorn main:app --reload
```

Backend runs at: **http://localhost:8000**  
API Docs: **http://localhost:8000/docs**

### Frontend Setup (Coming Soon)

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Configure environment
cp .env.example .env

# 4. Start development server
npm run dev
```

---

## 🏗️ Architecture

```
┌─────────────────┐
│ React Frontend  │  User Interface
│ (Port 3000)     │  • Patient chat interface
└────────┬────────┘  • Doctor dashboard
         │            • Admin panel
         │ HTTP/REST
         ▼
┌─────────────────┐
│ FastAPI Backend │  Business Logic
│ (Port 8000)     │  • REST API
│                 │  • Authentication
│  ┌────────────┐ │  • Email service
│  │ LangGraph  │ │
│  │ AI Agent   │ │  Embedded Agent
│  └────────────┘ │  • Natural language processing
└────────┬────────┘  • Appointment booking logic
         │
         │ SQLAlchemy ORM
         ▼
┌─────────────────┐
│   PostgreSQL    │  Data Storage
│   Database      │  • Users, Doctors, Patients
└─────────────────┘  • Appointments, OTP codes
```

---

## ✨ Features

### Backend (✅ Complete)
- 🔐 **Multi-tier Authentication**
  - Admins: JWT tokens
  - Doctors: Email OTP (passwordless)
  - AI Agent: API keys
- 🤖 **LangGraph AI Agent**
  - Natural language understanding
  - Appointment booking/canceling/rescheduling
  - Doctor availability queries
- 📧 **Email Integration**
  - SendGrid for OTP delivery
  - Appointment notifications
- 🗄️ **PostgreSQL Database**
  - Async SQLAlchemy ORM
  - Full CRUD operations
- 📚 **Auto-generated API Docs**
  - Swagger UI at `/docs`
  - ReDoc at `/redoc`

### Frontend (📅 Planned)
- 💬 **Patient Chat Interface**
  - Conversational appointment booking
  - Natural language queries
- 👨‍⚕️ **Doctor Dashboard**
  - View appointments
  - Update availability
- 👨‍💼 **Admin Panel**
  - Manage doctors/patients
  - System analytics

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL + SQLAlchemy
- **AI**: LangGraph + Grok-4 (xAI)
- **Auth**: JWT + OTP
- **Email**: SendGrid

### Frontend (Coming Soon)
- **Framework**: React 18
- **State**: Redux Toolkit / Zustand
- **UI**: Tailwind CSS / Material-UI
- **API Client**: Axios / React Query

---

## 📖 Documentation

Each component has its own detailed documentation:

### Backend
- [Backend README](backend/README.md) - Setup and API reference
- [Agent Migration Guide](docs/AGENT_MIGRATION.md) - CSV to API migration
- [SendGrid Setup](docs/SENDGRID_SETUP.md) - Email configuration
- [Doctor API Testing](docs/DOCTOR_API_TESTING.md) - Testing guide
- [Integration Testing](docs/INTEGRATION_TESTING.md) - End-to-end tests

### Frontend (Coming Soon)
- Frontend README - Component library and routing
- UI/UX Guide - Design system and patterns

---

## 🔧 Development Workflow

### Running Both Services

```bash
# Terminal 1: Backend
cd backend
uvicorn main:app --reload

# Terminal 2: Frontend (when available)
cd frontend
npm run dev
```

### Making Changes

1. **Backend changes**: Modify Python files in `backend/`
2. **Frontend changes**: Modify React files in `frontend/`
3. **Database changes**: Create migration scripts
4. **API changes**: Update OpenAPI schemas

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests (Coming Soon)
```bash
cd frontend
npm test
```

### Integration Tests
```bash
# Start both backend and frontend, then:
cd backend
pytest tests/integration/ -v
```

---

## 🚢 Deployment

### Backend (Production)

```bash
# Using Docker
cd backend
docker build -t dental-backend .
docker run -p 8000:8000 dental-backend

# Or directly
cd backend
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### Frontend (Production)

```bash
cd frontend
npm run build
# Deploy build/ folder to Netlify, Vercel, etc.
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **LangGraph** - Agent workflow orchestration
- **xAI Grok** - Conversational AI
- **PostgreSQL** - Reliable database
- **SendGrid** - Email delivery

---

## 📞 Support

- 📧 Email: support@example.com
- 📝 Issues: [GitHub Issues](https://github.com/eoladapo/Dental-Appointment-Booking-/issues)
- 📖 Docs: [Documentation](docs/)

---

**Made with ❤️ for better dental care management**
