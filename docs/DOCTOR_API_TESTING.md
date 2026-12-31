# Doctor Dashboard API Testing Guide

## Authentication Flow

### 1. Request OTP Code
```bash
POST http://localhost:8000/api/v1/auth/doctor/request-otp
Content-Type: application/json

{
  "email": "doctor@example.com"
}
```

**Response:**
```json
{
  "success": true,
  "message": "OTP sent to your email"
}
```

### 2. Verify OTP and Get Token
```bash
POST http://localhost:8000/api/v1/auth/doctor/verify-otp
Content-Type: application/json

{
  "email": "doctor@example.com",
  "otp_code": "123456"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## Doctor Dashboard Endpoints

**Note:** All endpoints below require authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_token_here>
```

### Get My Profile
```bash
GET http://localhost:8000/api/v1/doctors/me/profile
Authorization: Bearer <your_token>
```

**Response:**
```json
{
  "id": 1,
  "name": "Dr. John Smith",
  "email": "john.smith@dental.com",
  "phone": "+1234567890",
  "specialization_id": 1,
  "specialization_name": "general dentistry",
  "is_active": true,
  "email_verified": true,
  "last_login": "2026-12-31T10:30:00",
  "created_at": "2026-01-01T00:00:00"
}
```

### Update My Profile
```bash
PUT http://localhost:8000/api/v1/doctors/me/profile
Authorization: Bearer <your_token>
Content-Type: application/json

{
  "name": "Dr. John Smith Jr.",
  "phone": "+1234567891"
}
```

**Notes:**
- Only include fields you want to update
- Changing email will reset `email_verified` to false and require OTP re-verification
- Email must be unique across all doctors

### Get My Appointments

#### All appointments
```bash
GET http://localhost:8000/api/v1/doctors/me/appointments
Authorization: Bearer <your_token>
```

#### Filter by status
```bash
GET http://localhost:8000/api/v1/doctors/me/appointments?status_filter=scheduled
Authorization: Bearer <your_token>
```

**Available status filters:**
- `scheduled` - upcoming appointments
- `completed` - past appointments
- `cancelled` - cancelled appointments

#### Pagination
```bash
GET http://localhost:8000/api/v1/doctors/me/appointments?skip=0&limit=20
Authorization: Bearer <your_token>
```

**Response:**
```json
[
  {
    "id": 1,
    "patient_id": 5,
    "doctor_id": 1,
    "date": "2026-12-31",
    "time": "14:30:00",
    "status": "scheduled",
    "notes": "Regular checkup",
    "patient_name": "Jane Doe",
    "doctor_name": "Dr. John Smith",
    "created_at": "2026-12-01T00:00:00"
  }
]
```

## Testing with Swagger UI

1. Start the server:
   ```bash
   uvicorn backend.main:app --reload
   ```

2. Open Swagger: http://localhost:8000/docs

3. Authenticate:
   - Use `/api/v1/auth/doctor/request-otp` to get OTP code
   - Use `/api/v1/auth/doctor/verify-otp` to get token
   - Click "Authorize" button at top right
   - Enter: `Bearer <your_token>`
   - Click "Authorize" and "Close"

4. Test endpoints:
   - `/api/v1/doctors/me/profile` - GET your profile
   - `/api/v1/doctors/me/profile` - PUT to update
   - `/api/v1/doctors/me/appointments` - GET your appointments

## Testing with cURL

```bash
# 1. Request OTP
curl -X POST http://localhost:8000/api/v1/auth/doctor/request-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"doctor@example.com"}'

# 2. Verify OTP (use code from email)
curl -X POST http://localhost:8000/api/v1/auth/doctor/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"doctor@example.com","otp_code":"123456"}'

# Save the token from response
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# 3. Get profile
curl -X GET http://localhost:8000/api/v1/doctors/me/profile \
  -H "Authorization: Bearer $TOKEN"

# 4. Update profile
curl -X PUT http://localhost:8000/api/v1/doctors/me/profile \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"phone":"+9876543210"}'

# 5. Get appointments
curl -X GET "http://localhost:8000/api/v1/doctors/me/appointments?status_filter=scheduled" \
  -H "Authorization: Bearer $TOKEN"
```

## Common Issues

### "Could not validate credentials"
- Token expired (default: 7 days)
- Token invalid
- Missing "Bearer " prefix
→ Request new OTP and get fresh token

### "Doctor not found"
- Doctor account inactive (`is_active=false`)
- Doctor deleted from database
→ Contact admin

### "Email already registered to another doctor"
- When updating email to one that exists
→ Use different email

### "OTP has expired"
- OTP valid for 5 minutes only
→ Use `/api/v1/auth/doctor/resend-otp` to get new code

### "Too many OTP requests"
- Rate limit: 3 requests per hour per email
→ Wait before requesting new OTP
