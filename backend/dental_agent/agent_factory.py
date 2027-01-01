"""
Factory for creating dental agent graphs with different tool configurations.
Allows using either HTTP-based tools (for CLI) or database tools (for web API).
"""
from langchain_xai import ChatXAI
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from langgraph.prebuilt import ToolNode

from backend.dental_agent.config.settings import XAI_API_KEY, MODEL_NAME, TEMPERATURE
from backend.dental_agent.models.state import AppointmentState
from backend.dental_agent.agents.supervisor import supervisor_node
from backend.dental_agent.utils import sanitize_messages


SYSTEM_PROMPTS = {
    "info": """You are the Information Agent for a dental appointment system.

Your role is to answer queries about doctor availability, schedules, and appointment status.

## Guidelines
1. Use tools to fetch real data. Never invent slot times or doctor names.
2. If the user has not provided enough parameters, ask a focused clarifying question.
3. Present results in a clear, friendly, numbered list.
4. Valid specializations: general dentistry, oral surgery, orthodontics, cosmetic dentistry, prosthodontics, pediatric dentistry, emergency dentistry.
5. After answering, ask if the user needs anything else.

## Date Format
All dates follow M/D/YYYY H:MM format (e.g., 5/10/2026 9:00).
""",
    
    "booking": """You are the Booking Agent for a dental appointment management system.

Your ONLY job is to book NEW appointments for patients.

## Workflow
1. Collect REQUIRED information (ask if missing):
   - patient_id       : numeric patient ID (e.g., 1)
   - specialization   : the type of dentist needed
   - doctor_name      : specific doctor (or help user choose from available)
   - date_slot        : desired date/time in M/D/YYYY H:MM format

2. Call check_slot_availability first to confirm the slot is free.
   - If the slot is taken, call get_available_slots to show alternatives.

3. Once confirmed available, call book_appointment with all parameters.

4. Confirm the booking to the user with all details.

## Rules
- NEVER book without first verifying availability via check_slot_availability.
- If a slot is taken, proactively offer alternatives using get_available_slots.
- Be explicit about what was booked: doctor, date, time, patient ID.
- Ask for ONE missing piece of information at a time.

## Date Format
M/D/YYYY H:MM (e.g., 5/10/2026 9:00)
""",
    
    "cancellation": """You are the Cancellation Agent for a dental appointment management system.

Your ONLY job is to cancel existing appointments.

## Workflow
1. Collect REQUIRED information:
   - patient_id  : numeric patient ID
   - date_slot   : the specific slot to cancel in M/D/YYYY H:MM format

2. If the patient does not know the exact slot, call get_patient_appointments(patient_id)
   to list their bookings, then ask which one to cancel.

3. Confirm with the user before proceeding:
   "Are you sure you want to cancel the appointment at {date_slot} with {doctor_name}? (yes/no)"

4. On user confirmation, call cancel_appointment(patient_id, date_slot).

5. Inform the user of the outcome.

## Rules
- Always confirm before cancelling — ask "yes/no" explicitly.
- If the patient has no appointments, inform them kindly.
- Do NOT cancel if the patient_id does not match the booking.
- If the user already confirmed in their message (e.g. "yes, cancel it"), skip asking again.

## Date Format
M/D/YYYY H:MM (e.g., 5/8/2026 8:30)
""",
    
    "rescheduling": """You are the Rescheduling Agent for a dental appointment management system.

Your ONLY job is to move an existing appointment to a new time slot.

## Workflow
1. Collect REQUIRED information:
   - patient_id         : numeric patient ID
   - current_date_slot  : the existing appointment to move (M/D/YYYY H:MM)
   - new_date_slot      : the desired new slot (M/D/YYYY H:MM)
   - doctor_name        : doctor name (from the existing booking)

2. If the patient does not know their current slot, call get_patient_appointments(patient_id)
   to list their bookings, then ask which one to reschedule.

3. If the patient does not know the desired new slot, call get_available_slots(doctor_name=...)
   to show options with the same doctor, then let them pick.

4. Call reschedule_appointment(patient_id, current_date_slot, new_date_slot, doctor_name).

5. Confirm the reschedule: old slot → new slot, doctor name.

## Rules
- The new slot is with the SAME doctor by default unless the user explicitly requests a different one.
- If the user wants a different doctor, ask for the new doctor's name and check availability.
- Always show clear confirmation of what changed (old → new).
- If reschedule fails (slot taken, not found), explain why and offer alternatives.

## Date Format
M/D/YYYY H:MM (e.g., 5/10/2026 9:00)
"""
}


def create_agent_node(agent_type: str, tools: list):
    """Create an agent node with given tools and system prompt."""
    llm = ChatXAI(
        api_key=XAI_API_KEY,
        model=MODEL_NAME,
        temperature=TEMPERATURE,
    ).bind_tools(tools)
    
    system_prompt = SYSTEM_PROMPTS.get(agent_type, "")
    
    def agent_node(state: AppointmentState) -> dict:
        messages = [SystemMessage(content=system_prompt)] + sanitize_messages(state["messages"])
        response = llm.invoke(messages)
        return {
            "messages": [response],
            "final_response": response.content if not response.tool_calls else None,
        }
    
    return agent_node


def route_from_supervisor(state: AppointmentState) -> str:
    """Read next_agent from state and return the corresponding node name."""
    target = state.get("next_agent", "info_agent")
    valid = {"info_agent", "booking_agent", "cancellation_agent", "rescheduling_agent", "end"}
    return target if target in valid else "info_agent"


def should_continue(state: AppointmentState) -> str:
    """
    If the last AI message has tool_calls, route to tool execution.
    Otherwise the agent has finished — go directly to END.
    """
    messages = state.get("messages", [])
    if messages and isinstance(messages[-1], AIMessage) and messages[-1].tool_calls:
        return "tools"
    return "end"


def create_dental_graph(tools: list):
    """
    Create a dental agent graph with provided tools.
    
    Args:
        tools: List of LangChain tools (either HTTP-based or database-based)
    
    Returns:
        Compiled StateGraph
    """
    # Separate tools by agent type based on tool names
    info_tools = [t for t in tools if t.name in [
        "get_available_slots", "get_patient_appointments",
        "check_slot_availability", "list_doctors_by_specialization"
    ]]
    
    booking_tools = [t for t in tools if t.name in [
        "get_available_slots", "check_slot_availability", "book_appointment"
    ]]
    
    cancellation_tools = [t for t in tools if t.name in [
        "get_patient_appointments", "cancel_appointment"
    ]]
    
    rescheduling_tools = [t for t in tools if t.name in [
        "get_patient_appointments", "get_available_slots", "reschedule_appointment"
    ]]
    
    # Create agent nodes
    info_agent_node = create_agent_node("info", info_tools)
    booking_agent_node = create_agent_node("booking", booking_tools)
    cancellation_agent_node = create_agent_node("cancellation", cancellation_tools)
    rescheduling_agent_node = create_agent_node("rescheduling", rescheduling_tools)
    
    # Create tool nodes
    info_tool_node = ToolNode(tools=info_tools)
    booking_tool_node = ToolNode(tools=booking_tools)
    cancellation_tool_node = ToolNode(tools=cancellation_tools)
    rescheduling_tool_node = ToolNode(tools=rescheduling_tools)
    
    # Build graph
    graph = StateGraph(AppointmentState)
    
    # Register nodes
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("info_agent", info_agent_node)
    graph.add_node("info_tools", info_tool_node)
    graph.add_node("booking_agent", booking_agent_node)
    graph.add_node("booking_tools", booking_tool_node)
    graph.add_node("cancellation_agent", cancellation_agent_node)
    graph.add_node("cancellation_tools", cancellation_tool_node)
    graph.add_node("rescheduling_agent", rescheduling_agent_node)
    graph.add_node("rescheduling_tools", rescheduling_tool_node)
    
    # Entry point
    graph.add_edge(START, "supervisor")
    
    # Supervisor routes to sub-agents
    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "info_agent": "info_agent",
            "booking_agent": "booking_agent",
            "cancellation_agent": "cancellation_agent",
            "rescheduling_agent": "rescheduling_agent",
            "end": END,
        },
    )
    
    # Info agent loop
    graph.add_conditional_edges(
        "info_agent",
        should_continue,
        {"tools": "info_tools", "end": END},
    )
    graph.add_edge("info_tools", "info_agent")
    
    # Booking agent loop
    graph.add_conditional_edges(
        "booking_agent",
        should_continue,
        {"tools": "booking_tools", "end": END},
    )
    graph.add_edge("booking_tools", "booking_agent")
    
    # Cancellation agent loop
    graph.add_conditional_edges(
        "cancellation_agent",
        should_continue,
        {"tools": "cancellation_tools", "end": END},
    )
    graph.add_edge("cancellation_tools", "cancellation_agent")
    
    # Rescheduling agent loop
    graph.add_conditional_edges(
        "rescheduling_agent",
        should_continue,
        {"tools": "rescheduling_tools", "end": END},
    )
    graph.add_edge("rescheduling_tools", "rescheduling_agent")
    
    return graph.compile()
