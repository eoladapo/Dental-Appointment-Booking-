# 🐍 Dental Appointment Backend

FastAPI backend with embedded LangGraph AI agent for dental appointment management.

## 📋 Prerequisites

- Python 3.10+
- PostgreSQL 14+
- xAI API Key (for Grok-4)
- SendGrid API Key (optional, for email OTP)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example
cp .env.example .env

# Edit .env with your settings
```

**Required settings:**
```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/dental_appointments
SECRET_KEY=your-secret-key-minimum-32-characters
AGENT_API_KEY=agent-api-key-for-production
XAI_API_KEY=xai-your-actual-api-key
```

### 3. Setup Database

```bash
# Make sure PostgreSQL is running
# Then initialize database:
python init_db.py
```

This creates:
- All database tables
- Admin user (username: `admin`, password: `admin123`)
- Sample doctors and specializations
- Migrates CSV data

### 4. Start Server

```bash
uvicorn main:app --reload
```

Server runs at: **http://localhost:8000**

## 📚 API Documentation

Once the server is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🛣️ API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Admin login (JWT)
- `POST /api/v1/auth/doctor/request-otp` - Request OTP code
- `POST /api/v1/auth/doctor/verify-otp` - Verify OTP and get token

### Agent
- `POST /api/v1/agent/chat` - Chat with AI agent (natural language)
- `DELETE /api/v1/agent/session/{id}` - Clear conversation session

### Doctors
- `GET /api/v1/doctors/` - List all doctors
- `GET /api/v1/doctors/{id}` - Get doctor details
- `GET /api/v1/doctors/me/profile` - Get own profile (auth)
- `PUT /api/v1/doctors/me/profile` - Update own profile (auth)
- `GET /api/v1/doctors/me/appointments` - View own appointments (auth)

### Patients
- `GET /api/v1/patients/` - List patients
- `POST /api/v1/patients/` - Create patient
- `GET /api/v1/patients/{id}` - Get patient details
- `GET /api/v1/patients/search/{query}` - Search patients

### Appointments
- `GET /api/v1/appointments/` - List appointments (with filters)
- `POST /api/v1/appointments/` - Create appointment
- `GET /api/v1/appointments/{id}` - Get appointment
- `PUT /api/v1/appointments/{id}` - Update appointment
- `DELETE /api/v1/appointments/{id}` - Delete appointment

## 🤖 AI Agent Usage

The embedded LangGraph agent handles natural language queries:

```bash
# Example request
curl -X POST http://localhost:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me available orthodontist appointments",
    "session_id": "test-session-1"
  }'
```

**Agent capabilities:**
- Book appointments
- Cancel appointments
- Reschedule appointments
- Check availability
- List doctors by specialization

## 🏗️ Project Structure

```
backend/
├── api/                    # API endpoints
│   └── v1/
│       ├── agent.py        # AI agent chat endpoint
│       ├── auth.py         # Admin authentication
│       ├── doctor_auth.py  # Doctor OTP auth
│       ├── appointments.py # Appointment CRUD
│       ├── doctors.py      # Doctor management
│       └── patients.py     # Patient management
│
├── core/                   # Core utilities
│   ├── config.py           # Settings
│   ├── security.py         # JWT & hashing
│   └── dependencies.py     # Auth dependencies
│
├── dental_agent/           # LangGraph AI Agent
│   ├── agents/
│   │   └── supervisor.py   # Router agent
│   ├── tools/
│   │   └── database_tools.py  # Direct DB access
│   ├── agent_factory.py    # Dynamic agent builder
│   └── utils.py            # Helpers
│
├── models/                 # SQLAlchemy models
│   ├── appointment.py
│   ├── doctor.py
│   ├── patient.py
│   ├── user.py
│   └── login_otp.py
│
├── schemas/                # Pydantic schemas
│   ├── agent.py
│   ├── appointment.py
│   ├── doctor.py
│   └── patient.py
│
├── services/               # Business logic
│   └── email_service.py    # SendGrid integration
│
├── database.py             # DB connection
├── init_db.py              # Database initialization
├── main.py                 # FastAPI app
└── requirements.txt        # Dependencies
```

## 🔐 Authentication Types

### 1. Admin (JWT)
```bash
POST /api/v1/auth/login
{
  "username": "admin",
  "password": "admin123"
}
```
Returns JWT token (30 min expiry)

### 2. Doctor (OTP)
```bash
# Step 1: Request OTP
POST /api/v1/auth/doctor/request-otp
{
  "email": "doctor@clinic.com"
}

# Step 2: Verify OTP (from email)
POST /api/v1/auth/doctor/verify-otp
{
  "email": "doctor@clinic.com",
  "otp_code": "123456"
}
```
Returns JWT token (7 days expiry)

### 3. Agent (API Key)
```bash
# Include in headers
X-API-Key: agent-api-key-from-env
```
No expiry, for agent-to-backend communication

## 🧪 Testing

```bash
# Run tests
pytest tests/ -v

# With coverage
pytest --cov=. tests/

# Test specific endpoint
pytest tests/test_agent.py -v
```

## 🐳 Docker

```bash
# Build image
docker build -t dental-backend .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://..." \
  -e XAI_API_KEY="xai-..." \
  dental-backend
```

## 📊 Database Schema

```sql
users               doctors              patients
├─ id               ├─ id                ├─ id
├─ username         ├─ name              ├─ name
├─ email            ├─ email             ├─ email
├─ password_hash    ├─ phone             ├─ phone
└─ is_superuser     ├─ specialization_id └─ date_of_birth
                    ├─ is_active
                    └─ email_verified

appointments        specializations      login_otp
├─ id               ├─ id                ├─ id
├─ patient_id       ├─ name              ├─ doctor_id
├─ doctor_id        └─ description       ├─ otp_code
├─ date                                  ├─ expires_at
├─ time                                  └─ is_used
├─ status
└─ notes
```

## 🔧 Configuration

All configuration is in `.env`:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

# Security
SECRET_KEY=your-secret-key-here
AGENT_API_KEY=agent-key-here

# xAI
XAI_API_KEY=xai-your-key
MODEL_NAME=grok-4
TEMPERATURE=0

# Email (optional)
EMAIL_ENABLED=true
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=SG.your-key
FROM_EMAIL=noreply@example.com

# App
DEBUG=True
BACKEND_CORS_ORIGINS=http://localhost:3000
```

## 🚨 Troubleshooting

### ModuleNotFoundError
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Database Connection Error
```bash
# Check PostgreSQL is running
pg_isready

# Verify DATABASE_URL in .env
```

### OTP Not Received
```bash
# Check email service configuration
# For dev: Use EMAIL_PROVIDER=console to see OTPs in logs
```

## 📈 Performance

- **Agent Response**: ~200-500ms (direct DB access)
- **API Endpoints**: ~50-100ms average
- **Database Queries**: Optimized with indexes

## 🔒 Security

- Passwords hashed with bcrypt
- JWT tokens with expiration
- Rate limiting on OTP requests (3/hour)
- Input validation with Pydantic
- SQL injection prevention via ORM

## 📞 Support

- Check [main README](../README.md)
- See [documentation](../docs/)
- Open [GitHub issue](https://github.com/eoladapo/Dental-Appointment-Booking-/issues)
