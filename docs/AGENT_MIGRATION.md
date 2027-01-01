# Agent Migration Guide: CSV to API

## Overview

The dental appointment agent has been migrated from CSV-based storage to FastAPI backend with PostgreSQL database.

## What Changed

### Before (CSV-based)
- Tools read/wrote directly to `doctor_availability.csv`
- Data stored in flat file format
- No real-time synchronization
- Limited query capabilities

### After (API-based)
- Tools make HTTP requests to FastAPI backend
- Data stored in PostgreSQL database
- Real-time updates across all clients
- Full CRUD operations with relationships
- Authentication via API key

## Architecture

```
┌─────────────────┐
│  LangGraph      │
│  Agent          │
│  (dental_agent) │
└────────┬────────┘
         │
         │ HTTP + API Key
         │
┌────────▼────────┐
│  FastAPI        │
│  Backend        │
│  (backend)      │
└────────┬────────┘
         │
         │ SQLAlchemy
         │
┌────────▼────────┐
│  PostgreSQL     │
│  Database       │
└─────────────────┘
```

## Configuration

### Environment Variables (.env)

```bash
# Backend API Configuration (for agent tools)
API_BASE_URL=http://localhost:8000/api/v1
AGENT_API_KEY=agent-api-key-change-this-in-production

# xAI API Configuration
XAI_API_KEY=xai-your-api-key-here
MODEL_NAME=grok-4
TEMPERATURE=0
```

### Backend Must Be Running

The agent now requires the FastAPI backend to be running:

```bash
# Terminal 1: Start backend
uvicorn backend.main:app --reload

# Terminal 2: Run agent
python main.py
```

## Tool Changes

### Old Tools (Removed)
- `dental_agent/tools/csv_reader.py`
- `dental_agent/tools/csv_writer.py`

### New Tools
- `dental_agent/tools/api_client.py` - HTTP client for backend API
- `dental_agent/tools/api_tools.py` - LangChain tools using API

### Tool Function Mapping

| Function | Old (CSV) | New (API) | Status |
|----------|-----------|-----------|--------|
| `get_available_slots()` | ✅ | ✅ | Migrated |
| `get_patient_appointments()` | ✅ | ✅ | Migrated |
| `check_slot_availability()` | ✅ | ✅ | Migrated |
| `list_doctors_by_specialization()` | ✅ | ✅ | Migrated |
| `book_appointment()` | ✅ | ✅ | Migrated |
| `cancel_appointment()` | ✅ | ✅ | Migrated |
| `reschedule_appointment()` | ✅ | ✅ | Migrated |

## API Tool Details

### Date Format Conversion

**Agent format:** `M/D/YYYY H:MM` (e.g., `5/10/2026 9:00`)
**API format:** `YYYY-MM-DD` + `HH:MM:SS` (e.g., `2026-05-10` + `09:00:00`)

The tools handle conversion automatically via `_parse_date_slot()` and `_format_date_slot()`.

### Available Slots Generation

Since the database doesn't store "available" slots (only booked ones), the `get_available_slots()` tool:

1. Fetches all scheduled appointments
2. Generates time slots for next 30 days (9am-5pm, hourly)
3. Filters out booked slots
4. Returns available slots with doctor info

### Appointment Status

- `scheduled` - Active upcoming appointment
- `completed` - Past appointment marked complete
- `cancelled` - Cancelled appointment (soft delete)

## Authentication

### Agent API Key

The agent authenticates using the `X-API-Key` header:

```python
headers = {
    "X-API-Key": AGENT_API_KEY,
    "Content-Type": "application/json"
}
```

This is verified by the `verify_agent_key()` dependency in `backend/core/dependencies.py`.

**Security Note:** Change the default API key in production!

```bash
# Generate a secure key
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Error Handling

### Connection Errors

If the backend is not running:

```python
httpx.ConnectError: [Errno 10061] Connect call failed ('127.0.0.1', 8000)
```

**Solution:** Start the backend server first.

### Authentication Errors

If API key is invalid:

```json
{
  "detail": "Invalid or missing API key"
}
```

**Solution:** Check `AGENT_API_KEY` matches between `.env` and backend config.

### Date Format Errors

```python
ValueError: Invalid date_slot format '5-10-2026 9:00'. Expected M/D/YYYY H:MM
```

**Solution:** Use correct format with slashes and 12/24-hour time.

## Testing the Integration

### 1. Start Backend

```bash
uvicorn backend.main:app --reload
```

Verify at: http://localhost:8000/docs

### 2. Test API Directly

```bash
# Test with agent API key
curl -X GET http://localhost:8000/api/v1/doctors/ \
  -H "X-API-Key: agent-api-key-change-this-in-production"
```

### 3. Run Agent

```bash
python main.py
```

Try commands:
- "Show me available slots with Dr. John Doe"
- "Book an appointment for patient 1 with Dr. John Doe on 5/10/2026 at 9:00"
- "Show my appointments" (patient ID 1)
- "Cancel my appointment on 5/10/2026 at 9:00"

## Migration Benefits

### ✅ Advantages

1. **Real-time sync** - Multiple agents/users see same data
2. **Data integrity** - Database constraints prevent conflicts
3. **Scalability** - Can handle thousands of appointments
4. **Rich queries** - Filter by doctor, patient, status, date ranges
5. **Audit trail** - Track created_at, updated_at timestamps
6. **Relationships** - Doctors ↔ Specializations ↔ Appointments ↔ Patients
7. **Security** - API key authentication, input validation
8. **Extensibility** - Easy to add features (notifications, reminders, etc.)

### ⚠️ Considerations

1. **Dependency** - Requires backend server to be running
2. **Network** - HTTP calls add latency vs direct file access
3. **Complexity** - More moving parts to manage
4. **Setup** - Need PostgreSQL + backend configuration

## Rollback (CSV mode)

If you need to revert to CSV mode temporarily:

1. Keep the old CSV file: `doctor_availability.csv`
2. Restore old tool imports in agent files:
   ```python
   # Instead of:
   from dental_agent.tools.api_tools import ...
   
   # Use:
   from dental_agent.tools.csv_reader import ...
   from dental_agent.tools.csv_writer import ...
   ```
3. The old tools are still in the codebase (not deleted)

## Future Enhancements

With API backend, we can now add:

- [ ] Real-time notifications (email/SMS reminders)
- [ ] Doctor dashboard (view appointments, update availability)
- [ ] Patient portal (self-service booking)
- [ ] Analytics (appointment trends, no-show rates)
- [ ] Multi-clinic support (chain of dental clinics)
- [ ] Payment integration
- [ ] Insurance verification
- [ ] Medical records integration

## Support

For issues:
1. Check backend logs: `uvicorn` output
2. Check agent logs: console output
3. Test API endpoints in Swagger: http://localhost:8000/docs
4. Verify `.env` configuration matches
5. Confirm PostgreSQL is running and accessible
