"""
Agent endpoint for natural language interaction with the dental appointment system.
Processes patient messages through LangGraph multi-agent system.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.messages import HumanMessage, AIMessage
import uuid

from backend.database import get_db
from backend.schemas.agent import AgentChatRequest, AgentChatResponse
from backend.dental_agent.agent_factory import create_dental_graph

router = APIRouter()

# In-memory session storage (should use Redis in production)
_sessions = {}


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return str(uuid.uuid4())


def create_database_tools(db: AsyncSession):
    """
    Create LangChain-compatible tools from DatabaseTools class.
    These tools will be used by the agent instead of HTTP-based tools.
    """
    from langchain_core.tools import tool
    
    db_tools = DatabaseTools(db)
    
    @tool
    async def get_available_slots(
        specialization: str = "",
        doctor_name: str = "",
        date_filter: str = "",
    ) -> list:
        """
        Return available appointment slots.
        
        Args:
            specialization: Filter by specialization, e.g. 'orthodontist'. Leave empty to skip.
            doctor_name: Filter by doctor name (case-insensitive), e.g. 'emily johnson'. Leave empty to skip.
            date_filter: Filter by date string M/D/YYYY, e.g. '5/10/2026'. Leave empty to skip.
        
        Returns:
            List of dicts with keys: date_slot, specialization, doctor_name, doctor_id.
        """
        return await db_tools.get_available_slots(specialization, doctor_name, date_filter)
    
    @tool
    async def get_patient_appointments(patient_id: str) -> list:
        """
        Return all booked appointments for a given patient ID.
        
        Args:
            patient_id: Numeric patient ID string, e.g. '1'.
        
        Returns:
            List of dicts with appointment details.
        """
        return await db_tools.get_patient_appointments(patient_id)
    
    @tool
    async def check_slot_availability(doctor_name: str, date_slot: str) -> dict:
        """
        Check if a specific doctor slot is available.
        
        Args:
            doctor_name: Doctor name, e.g. 'emily johnson'.
            date_slot: Slot string in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
        
        Returns:
            Dict with availability status.
        """
        return await db_tools.check_slot_availability(doctor_name, date_slot)
    
    @tool
    async def list_doctors_by_specialization(specialization: str) -> list:
        """
        Return distinct doctor names for a given specialization.
        
        Args:
            specialization: e.g. 'orthodontist'.
        
        Returns:
            Sorted list of doctor name strings.
        """
        return await db_tools.list_doctors_by_specialization(specialization)
    
    @tool
    async def book_appointment(patient_id: str, doctor_name: str, date_slot: str) -> dict:
        """
        Book an appointment.
        
        Args:
            patient_id: Numeric patient ID string, e.g. '1'.
            doctor_name: Doctor name (case-insensitive), e.g. 'emily johnson'.
            date_slot: Slot in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
        
        Returns:
            Dict with success status and message.
        """
        return await db_tools.book_appointment(patient_id, doctor_name, date_slot)
    
    @tool
    async def cancel_appointment(patient_id: str, date_slot: str) -> dict:
        """
        Cancel an appointment.
        
        Args:
            patient_id: Patient whose appointment to cancel.
            date_slot: Slot in M/D/YYYY H:MM format to cancel.
        
        Returns:
            Dict with success status and message.
        """
        return await db_tools.cancel_appointment(patient_id, date_slot)
    
    @tool
    async def reschedule_appointment(
        patient_id: str,
        current_date_slot: str,
        new_date_slot: str,
        doctor_name: str,
    ) -> dict:
        """
        Reschedule an appointment.
        
        Args:
            patient_id: Patient whose appointment to reschedule.
            current_date_slot: Existing booked slot (M/D/YYYY H:MM).
            new_date_slot: Desired new slot (M/D/YYYY H:MM).
            doctor_name: Doctor name.
        
        Returns:
            Dict with success status and message.
        """
        return await db_tools.reschedule_appointment(
            patient_id, current_date_slot, new_date_slot, doctor_name
        )
    
    return [
        get_available_slots,
        get_patient_appointments,
        check_slot_availability,
        list_doctors_by_specialization,
        book_appointment,
        cancel_appointment,
        reschedule_appointment,
    ]


@router.post("/chat", response_model=AgentChatResponse)
async def chat_with_agent(
    request: AgentChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Process natural language messages through the LangGraph dental agent.
    
    This endpoint allows patients to interact with the appointment system
    using conversational language. The agent handles:
    - Checking available slots
    - Booking appointments
    - Cancelling appointments
    - Rescheduling appointments
    - Answering questions about doctors and availability
    
    **Example:**
    ```
    POST /api/v1/agent/chat
    {
        "message": "I need an orthodontist appointment next week",
        "user_id": "patient-123",
        "session_id": "abc-def-ghi"
    }
    ```
    """
    try:
        # Generate or retrieve session ID
        session_id = request.session_id or generate_session_id()
        
        # Get or create session state
        if session_id not in _sessions:
            _sessions[session_id] = {
                "messages": [],
                "user_id": request.user_id
            }
        
        session_state = _sessions[session_id]
        
        # Add user message to history
        session_state["messages"].append(HumanMessage(content=request.message))
        
        # Create database tools for this request
        tools = create_database_tools(db)
        
        # Create agent graph with database tools
        dental_graph = create_dental_graph(tools)
        
        # Run the agent graph
        state = {
            "messages": session_state["messages"]
        }
        
        result = await dental_graph.ainvoke(state)
        
        # Extract the final response
        final_response = ""
        if result.get("messages"):
            last_message = result["messages"][-1]
            if isinstance(last_message, AIMessage):
                final_response = last_message.content
        
        # Update session with all messages
        session_state["messages"] = result.get("messages", [])
        
        return AgentChatResponse(
            response=final_response or "I'm here to help with your dental appointments. How can I assist you?",
            session_id=session_id,
            agent_used=result.get("next_agent", "supervisor")
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent processing failed: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear a conversation session.
    
    Use this to start a fresh conversation or when the user logs out.
    """
    if session_id in _sessions:
        del _sessions[session_id]
        return {"message": "Session cleared successfully"}
    else:
        return {"message": "Session not found"}


@router.get("/sessions")
async def list_sessions():
    """
    List all active sessions (for debugging/admin purposes).
    """
    return {
        "active_sessions": len(_sessions),
        "sessions": [
            {
                "session_id": sid,
                "message_count": len(data["messages"]),
                "user_id": data.get("user_id")
            }
            for sid, data in _sessions.items()
        ]
    }
