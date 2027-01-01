"""
API client for interacting with the FastAPI backend.
Replaces CSV-based tools with HTTP API calls.
"""
import httpx
from typing import List, Dict, Optional
from datetime import datetime
from dental_agent.config.settings import API_BASE_URL, AGENT_API_KEY


class DentalAPIClient:
    """Client for making authenticated requests to the dental appointment API."""
    
    def __init__(self, base_url: str = None, api_key: str = None):
        self.base_url = base_url or API_BASE_URL
        self.api_key = api_key or AGENT_API_KEY
        self.headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
    
    def _get(self, endpoint: str, params: dict = None) -> dict:
        """Make GET request to API."""
        url = f"{self.base_url}{endpoint}"
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
    
    def _post(self, endpoint: str, data: dict) -> dict:
        """Make POST request to API."""
        url = f"{self.base_url}{endpoint}"
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, headers=self.headers, json=data)
            response.raise_for_status()
            return response.json()
    
    def _put(self, endpoint: str, data: dict) -> dict:
        """Make PUT request to API."""
        url = f"{self.base_url}{endpoint}"
        with httpx.Client(timeout=30.0) as client:
            response = client.put(url, headers=self.headers, json=data)
            response.raise_for_status()
            return response.json()
    
    def _delete(self, endpoint: str) -> dict:
        """Make DELETE request to API."""
        url = f"{self.base_url}{endpoint}"
        with httpx.Client(timeout=30.0) as client:
            response = client.delete(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
    
    # Doctor endpoints
    def list_doctors(self, skip: int = 0, limit: int = 100) -> List[Dict]:
        """List all doctors."""
        return self._get("/doctors/", params={"skip": skip, "limit": limit})
    
    def get_doctors_by_specialization(self, specialization: str) -> List[Dict]:
        """Get doctors by specialization."""
        return self._get(f"/doctors/specialization/{specialization}")
    
    # Patient endpoints
    def create_patient(self, name: str, email: str = None, phone: str = None) -> Dict:
        """Create a new patient."""
        data = {"name": name}
        if email:
            data["email"] = email
        if phone:
            data["phone"] = phone
        return self._post("/patients/", data)
    
    def get_patient(self, patient_id: int) -> Dict:
        """Get patient by ID."""
        return self._get(f"/patients/{patient_id}")
    
    def search_patients(self, query: str) -> List[Dict]:
        """Search patients by name, email, or phone."""
        return self._get(f"/patients/search/{query}")
    
    # Appointment endpoints
    def list_appointments(
        self,
        skip: int = 0,
        limit: int = 100,
        status: str = None,
        doctor_id: int = None,
        patient_id: int = None
    ) -> List[Dict]:
        """List appointments with optional filters."""
        params = {"skip": skip, "limit": limit}
        if status:
            params["status"] = status
        if doctor_id:
            params["doctor_id"] = doctor_id
        if patient_id:
            params["patient_id"] = patient_id
        return self._get("/appointments/", params=params)
    
    def get_appointment(self, appointment_id: int) -> Dict:
        """Get appointment by ID."""
        return self._get(f"/appointments/{appointment_id}")
    
    def create_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        date: str,  # YYYY-MM-DD
        time: str,  # HH:MM:SS
        notes: str = None
    ) -> Dict:
        """Create a new appointment."""
        data = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "date": date,
            "time": time,
            "status": "scheduled"
        }
        if notes:
            data["notes"] = notes
        return self._post("/appointments/", data)
    
    def update_appointment(
        self,
        appointment_id: int,
        date: str = None,
        time: str = None,
        status: str = None,
        notes: str = None
    ) -> Dict:
        """Update an appointment."""
        data = {}
        if date:
            data["date"] = date
        if time:
            data["time"] = time
        if status:
            data["status"] = status
        if notes is not None:
            data["notes"] = notes
        return self._put(f"/appointments/{appointment_id}", data)
    
    def cancel_appointment(self, appointment_id: int) -> Dict:
        """Cancel an appointment (soft delete - sets status to cancelled)."""
        return self.update_appointment(appointment_id, status="cancelled")
    
    def delete_appointment(self, appointment_id: int) -> Dict:
        """Hard delete an appointment."""
        return self._delete(f"/appointments/{appointment_id}")


# Global client instance
_client = None


def get_api_client() -> DentalAPIClient:
    """Get or create the global API client instance."""
    global _client
    if _client is None:
        _client = DentalAPIClient()
    return _client
