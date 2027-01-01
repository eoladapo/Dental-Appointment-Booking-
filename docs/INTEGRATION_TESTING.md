# Integration Testing Guide: Agent + Backend

## Overview

This guide walks through testing the complete integration between the LangGraph agent and FastAPI backend.

## Prerequisites

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/dental_appointments

# Security (generate new keys!)
SECRET_KEY=your-secret-key-at-least-32-characters-long-change-this
AGENT_API_KEY=agent-api-key-change-this-in-production

# xAI API
XAI_API_KEY=xai-your-actual-key-here

# Backend API
API_BASE_URL=http://localhost:8000/api/v1
```

### 3. Initialize Database

```bash
python backend/init_db.py
```

This creates:
- Database tables
- Admin user (username: `admin`, password: `admin123`)
- Sample doctors and specializations
- Migrated data from CSV

## Testing Workflow

### Step 1: Start Backend Server

```bash
# Terminal 1
uvicorn backend.main:app --reload
```

**Verify:** Open http://localhost:8000/docs - you should see Swagger UI

### Step 2: Test Backend API

#### Option A: Using Swagger UI

1. Go to http://localhost:8000/docs
2. Click "Authorize" button
3. Enter API key: `agent-api-key-change-this-in-production`
4. Test endpoints:
   - `GET /doctors/` - List all doctors
   - `GET /appointments/` - List all appointments
   - `GET /patients/` - List all patients

#### Option B: Using cURL

```bash
# Set API key
export API_KEY="agent-api-key-change-this-in-production"

# List doctors
curl -X GET http://localhost:8000/api/v1/doctors/ \
  -H "X-API-Key: $API_KEY"

# List appointments
curl -X GET http://localhost:8000/api/v1/appointments/ \
  -H "X-API-Key: $API_KEY"

# List patients
curl -X GET http://localhost:8000/api/v1/patients/ \
  -H "X-API-Key: $API_KEY"
```

**Expected:** JSON responses with doctors, appointments, and patients

### Step 3: Test Agent Tools Directly

Create a test script `test_agent_tools.py`:

```python
from dental_agent.tools.api_tools import (
    get_available_slots,
    list_doctors_by_specialization,
    check_slot_availability,
    get_patient_appointments,
    book_appointment,
    cancel_appointment,
)

# Test 1: List doctors by specialization
print("=== Test 1: List Orthodontists ===")
result = list_doctors_by_specialization.invoke({"specialization": "orthodontist"})
print(result)
print()

# Test 2: Get available slots
print("=== Test 2: Available Slots ===")
result = get_available_slots.invoke({
    "specialization": "orthodontist",
    "doctor_name": "",
    "date_filter": ""
})
print(f"Found {len(result)} available slots")
if result:
    print(f"First slot: {result[0]}")
print()

# Test 3: Check specific slot
print("=== Test 3: Check Slot Availability ===")
result = check_slot_availability.invoke({
    "doctor_name": "john doe",
    "date_slot": "5/10/2026 9:00"
})
print(result)
print()

# Test 4: Get patient appointments
print("=== Test 4: Patient Appointments ===")
result = get_patient_appointments.invoke({"patient_id": "1"})
print(f"Found {len(result)} appointments")
for appt in result:
    print(f"  - {appt['date_slot']} with {appt['doctor_name']} ({appt['status']})")
print()

# Test 5: Book appointment
print("=== Test 5: Book Appointment ===")
result = book_appointment.invoke({
    "patient_id": "1",
    "doctor_name": "john doe",
    "date_slot": "5/15/2026 10:00"
})
print(result)
print()

# Test 6: Cancel appointment
if result.get("success"):
    print("=== Test 6: Cancel Appointment ===")
    result = cancel_appointment.invoke({
        "patient_id": "1",
        "date_slot": "5/15/2026 10:00"
    })
    print(result)
```

Run:
```bash
python test_agent_tools.py
```

**Expected:** All tests pass with successful responses

### Step 4: Test Full Agent Workflow

Run the agent:

```bash
python main.py
```

#### Test Case 1: Information Query

**User:** "Show me available appointments with orthodontists"

**Expected Agent Behavior:**
1. Supervisor routes to Info Agent
2. Info Agent calls `list_doctors_by_specialization("orthodontist")`
3. Info Agent calls `get_available_slots(specialization="orthodontist")`
4. Returns formatted list of available slots

#### Test Case 2: Book Appointment

**User:** "Book an appointment for patient 1 with Dr. John Doe on 5/20/2026 at 2:00 PM"

**Expected Agent Behavior:**
1. Supervisor routes to Booking Agent
2. Booking Agent calls `check_slot_availability("john doe", "5/20/2026 14:00")`
3. If available, calls `book_appointment("1", "john doe", "5/20/2026 14:00")`
4. Returns confirmation with booking details

#### Test Case 3: View Appointments

**User:** "Show my appointments" (patient ID: 1)

**Expected Agent Behavior:**
1. Supervisor routes to Info Agent
2. Info Agent asks for patient ID if not in context
3. Calls `get_patient_appointments("1")`
4. Returns formatted list of patient's appointments

#### Test Case 4: Cancel Appointment

**User:** "Cancel my appointment on 5/20/2026 at 2:00 PM"

**Expected Agent Behavior:**
1. Supervisor routes to Cancellation Agent
2. Cancellation Agent asks for patient ID if not in context
3. Calls `get_patient_appointments("1")` to confirm
4. Asks for confirmation
5. Calls `cancel_appointment("1", "5/20/2026 14:00")`
6. Returns confirmation

#### Test Case 5: Reschedule Appointment

**User:** "Reschedule my appointment from 5/20/2026 2:00 PM to 5/21/2026 3:00 PM with Dr. John Doe"

**Expected Agent Behavior:**
1. Supervisor routes to Rescheduling Agent
2. Rescheduling Agent verifies old appointment exists
3. Checks new slot availability
4. Calls `reschedule_appointment("1", "5/20/2026 14:00", "5/21/2026 15:00", "john doe")`
5. Returns confirmation

## Verification Checklist

### Backend Health
- [ ] Server starts without errors
- [ ] Swagger UI accessible at http://localhost:8000/docs
- [ ] Database connection working
- [ ] API key authentication working

### Agent Tools
- [ ] `get_available_slots()` returns slots
- [ ] `list_doctors_by_specialization()` returns doctors
- [ ] `check_slot_availability()` returns correct status
- [ ] `get_patient_appointments()` returns appointments
- [ ] `book_appointment()` creates appointment in database
- [ ] `cancel_appointment()` updates appointment status
- [ ] `reschedule_appointment()` updates appointment date/time

### Agent Workflow
- [ ] Supervisor correctly routes to specialized agents
- [ ] Booking agent validates availability before booking
- [ ] Cancellation agent asks for confirmation
- [ ] Info agent provides clear formatted responses
- [ ] All agents handle errors gracefully
- [ ] Date format conversion works correctly

### Database
- [ ] Appointments created via agent appear in database
- [ ] Cancelled appointments have status="cancelled"
- [ ] Rescheduled appointments have updated date/time
- [ ] Patient and doctor relationships maintained

## Common Issues

### 1. Connection Refused

```
httpx.ConnectError: [Errno 10061] Connect call failed
```

**Solution:** Start backend server first

### 2. Invalid API Key

```
{"detail": "Invalid or missing API key"}
```

**Solution:** Verify `AGENT_API_KEY` matches in `.env` and backend config

### 3. Date Format Error

```
ValueError: Invalid date_slot format
```

**Solution:** Use format `M/D/YYYY H:MM` (e.g., `5/10/2026 9:00`)

### 4. Doctor Not Found

```
{"success": false, "message": "Doctor 'name' not found"}
```

**Solution:** 
- Check doctor exists: `GET /api/v1/doctors/`
- Use exact name from database (case-insensitive)

### 5. Slot Already Booked

```
{"success": false, "message": "Slot is already booked"}
```

**Solution:** Use `get_available_slots()` to find open slots

### 6. XAI API Key Error

```
langchain_core.exceptions.AuthenticationError
```

**Solution:** Set valid `XAI_API_KEY` in `.env`

## Performance Testing

### Load Test: Concurrent Bookings

Create `load_test.py`:

```python
import concurrent.futures
from dental_agent.tools.api_tools import book_appointment
import random

def book_random_appointment(patient_id):
    doctors = ["john doe", "emily johnson", "sarah wilson"]
    dates = [f"5/{day}/2026" for day in range(10, 30)]
    times = ["9:00", "10:00", "11:00", "14:00", "15:00"]
    
    doctor = random.choice(doctors)
    date = random.choice(dates)
    time = random.choice(times)
    date_slot = f"{date} {time}"
    
    result = book_appointment.invoke({
        "patient_id": str(patient_id),
        "doctor_name": doctor,
        "date_slot": date_slot
    })
    return result

# Test with 10 concurrent requests
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(book_random_appointment, i) for i in range(1, 11)]
    results = [f.result() for f in futures]

successes = sum(1 for r in results if r.get("success"))
print(f"Successful bookings: {successes}/10")
```

**Expected:** Most bookings succeed (some may fail due to slot conflicts)

## Next Steps

After successful integration testing:

1. **Frontend Development**
   - React application for doctor dashboard
   - Patient booking interface
   - Admin panel

2. **Additional Features**
   - Email notifications on booking/cancellation
   - SMS reminders
   - Calendar integration
   - Payment processing

3. **Production Deployment**
   - Change all default keys/passwords
   - Set up production database
   - Configure CORS for frontend domain
   - Set up SSL/HTTPS
   - Deploy to cloud (AWS, GCP, Azure)

## Monitoring

### Backend Logs

Watch backend logs for errors:
```bash
uvicorn backend.main:app --reload --log-level debug
```

### Agent Logs

Enable verbose logging in agent:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Database Queries

Monitor database activity:
```sql
-- PostgreSQL: Show active connections
SELECT * FROM pg_stat_activity WHERE datname = 'dental_appointments';

-- Show recent appointments
SELECT * FROM appointments ORDER BY created_at DESC LIMIT 10;
```

## Support

If issues persist:

1. Check backend server is running: http://localhost:8000/docs
2. Verify database connection
3. Test API endpoints with cURL/Swagger
4. Check `.env` configuration
5. Review error logs in both backend and agent
6. Ensure all dependencies installed: `pip install -r requirements.txt`
