# Dental Appointment System - Frontend

Modern React frontend for the dental appointment management system with AI-powered natural language booking.

## Tech Stack

- **React 19** - UI library with React Compiler
- **Vite** - Fast build tool and dev server
- **React Router v7** - Client-side routing
- **Axios** - HTTP client
- **TanStack Query** - Server state management
- **date-fns** - Date manipulation
- **Lucide React** - Icon library
- **ESLint** - Code linting

## Features

### 1. Patient Chat Interface
- Natural language appointment booking
- Real-time AI agent responses
- Appointment viewing, cancellation, and rescheduling
- Doctor search by specialization

### 2. Doctor Dashboard
- Email OTP authentication
- View scheduled appointments
- Update profile information
- Appointment management

### 3. Admin Panel
- Username/password authentication with JWT
- Onboard new doctors
- Manage doctor accounts
- View system-wide appointments

## Installation

```bash
# Install dependencies
npm install

# Create .env file (copy from .env.example)
cp .env.example .env

# Update .env with your backend URL
VITE_API_BASE_URL=http://localhost:8000
```

## Development

```bash
# Start development server (http://localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

## Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── api/            # API client and services
│   ├── components/     # Reusable components
│   │   ├── admin/     # Admin-specific components
│   │   ├── common/    # Shared components
│   │   ├── doctor/    # Doctor-specific components
│   │   └── patient/   # Patient/chat components
│   ├── contexts/       # React contexts
│   ├── hooks/          # Custom hooks
│   ├── pages/          # Page components
│   ├── utils/          # Utility functions
│   ├── App.jsx         # Root component with routing
│   └── main.jsx        # App entry point
├── .env                # Environment variables
├── .env.example        # Environment template
├── package.json        # Dependencies
└── vite.config.js      # Vite configuration
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API URL | `http://localhost:8000` |

## API Integration

The frontend communicates with the FastAPI backend at `http://localhost:8000`:

- **Patient Chat**: `POST /api/v1/agent/chat`
- **Doctor Auth**: `POST /api/v1/auth/doctor/*`
- **Admin Auth**: `POST /api/v1/auth/*`
- **Appointments**: `/api/v1/appointments/*`
- **Doctors**: `/api/v1/doctors/*`
- **Patients**: `/api/v1/patients/*`

## Key Dependencies

### Core
- `react` & `react-dom` - UI framework
- `vite` - Build tool
- `react-router-dom` - Routing

### API & State
- `axios` - HTTP requests
- `@tanstack/react-query` - Server state caching & synchronization

### UI & Utilities
- `date-fns` - Date formatting
- `lucide-react` - Icons

### Development
- `eslint` - Code quality
- `@vitejs/plugin-react` - React support with compiler

## Usage

### Patient Flow
1. Open chat interface
2. Type natural language (e.g., "Book an appointment with a dentist")
3. Agent processes request and responds
4. Confirm booking details

### Doctor Flow
1. Request OTP via email
2. Enter OTP to login
3. View dashboard with appointments
4. Manage profile

### Admin Flow
1. Login with username/password
2. Access admin panel
3. Onboard new doctors
4. Manage system

## Production Build

```bash
# Build optimized production bundle
npm run build

# Preview production build locally
npm run preview

# Deploy dist/ folder to hosting service
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT
