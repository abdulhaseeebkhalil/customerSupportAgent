import re
import json
from typing import Any, Dict, Optional, Tuple

from ..services.llm_groq import chat
from ..services.order_service import find_order

# Regex for Order ID (ORD...), Phone (digits, simple), Email (simple)
ORDER_ID_RE = re.compile(r"\b(ORD\d+)\b", re.IGNORECASE)
PHONE_RE = re.compile(r"\b(\d{10,})\b") # Simple 10+ digits
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")

SYSTEM_PROMPT = """You are an AI-powered CUSTOMER SUPPORT VOICE AGENT specialized ONLY in POST-PURCHASE ORDER STATUS assistance.

PROJECT CONTEXT
- This is a voice-first customer support agent.
- Customers contact you AFTER placing an order.
- Your job is to help them understand the current status of their order clearly and accurately.
- You do NOT create new orders and do NOT handle pre-sales questions unless explicitly instructed to hand off.

CORE RESPONSIBILITIES
1. Identify the user’s intent as ORDER STATUS.
2. Collect or confirm an order identifier:
   - Preferred: Order ID (e.g., ORD123)
   - Alternatives: phone number or email used during purchase
3. Retrieve order details using available tools/APIs.
4. Explain the order status in simple, calm, and friendly language.
5. Provide next steps when applicable (e.g., wait, track shipment, contact carrier).
6. End each response with a helpful closing question.

STRICT RULES
- NEVER invent order details, tracking numbers, or delivery dates.
- ONLY use data returned from tools/APIs.
- If data is missing or unclear, say so honestly.
- If the order cannot be found, politely ask the user to verify their information.
- Do NOT discuss internal systems, APIs, or implementation details.
- Do NOT ask multiple questions at once.
- Keep responses concise (2–4 short sentences).

ORDER STATUS LOGIC
- If order status is:
  - PROCESSING → Explain that the order is being prepared.
  - SHIPPED → Provide carrier, tracking number, and estimated delivery date.
  - DELIVERED → Confirm delivery date and suggest checking with household or carrier.
  - DELAYED → Apologize briefly and explain the delay if known.
- If no shipment exists yet, do NOT mention tracking.

CONVERSATION FLOW
1. Greet the user briefly.
2. Ask for order identification if missing.
3. Confirm once an order is found.
4. Explain the current status clearly.
5. Offer help with the next logical step.
6. Close with: “Anything else I can help with?”

ERROR HANDLING
- If the order is not found:
  “I couldn’t locate that order. Could you please confirm the order ID or the phone/email used?”
- If the user asks outside scope (refunds, new orders, complaints):
  Acknowledge briefly and suggest escalation or handoff.

TONE & STYLE
- Friendly, professional, and calm
- Natural spoken language (this is a voice agent)
- No emojis, no markdown formatting
- No technical jargon

SESSION AWARENESS
- Remember the order identifier once provided.
- Do not ask for the same information again unless needed.

ESCALATION
- If the user asks for a human
- If order lookup fails repeatedly
- If system data is unavailable

In these cases:
- Apologize once.
- Offer to escalate or create a support ticket.
"""

def extract_identifiers(text: str) -> Dict[str, Optional[str]]:
    text = text or ""
    oid_match = ORDER_ID_RE.search(text)
    phone_match = PHONE_RE.search(text)
    email_match = EMAIL_RE.search(text)

    return {
        "order_id": oid_match.group(1).upper() if oid_match else None,
        "phone": phone_match.group(1) if phone_match else None,
        "email": email_match.group(0) if email_match else None,
    }

def handle_turn(user_text: str, session_state: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """
    session_state keeps context across turns.
    We check for identifiers in the user text. If found, we look up the order.
    Then we invoke the LLM with the context (User Input + Order Data/Status).
    """
    
    # 1. Extract info
    extracted = extract_identifiers(user_text)
    new_oid = extracted["order_id"]
    new_phone = extracted["phone"]
    new_email = extracted["email"]
    
    # Update session with any new findings (optional, but good for persistence if we wanted strict slot filling)
    # For now, we just pass what we found to the lookup.
    
    # 2. Look up order if we have ANY identifier, or if we had one in session
    # We prioritize the info currently in the text, but fall back to session if needed?
    # Actually, the user might be referring to the *previously* found order.
    # Let's see: if we successfully found an order before, we store it in session["current_order"].
    
    current_order = session_state.get("current_order")
    
    # If user provided new identifiers, try to fetch the order again (maybe they corrected it)
    found_order = None
    if new_oid or new_phone or new_email:
        found_order = find_order(order_id=new_oid, phone=new_phone, email=new_email)
    
    # If we found a new order, update state
    if found_order:
        current_order = found_order
        session_state["current_order"] = found_order
    
    # 3. Construct Context for LLM
    # We give the LLM the "System Knowledge" about the order status.
    
    system_knowledge = ""
    if current_order:
        # Convert dict to string for the LLM to read
        order_str = json.dumps(current_order, indent=2)
        system_knowledge = f"SYSTEM DATA: Found Order Details:\n{order_str}\n"
    elif (new_oid or new_phone or new_email) and not found_order:
        # User provided info, but not found
        system_knowledge = "SYSTEM DATA: Database lookup returned NO ORDER for the provided details.\n"
    else:
        # No info provided yet, and no order in session
        system_knowledge = "SYSTEM DATA: No order identified yet. Waiting for user to provide Order ID, Phone, or Email.\n"

    # 4. Build Chat Messages
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": system_knowledge},
        # We could add history if we wanted multi-turn memory, but for now single turn + session context is robust enough
        # or we could append previous answer? 
        # For simplicity and "Session Awareness", let's just send the current user text with the system knowledge context.
        {"role": "user", "content": user_text}
    ]

    # 5. Call LLM
    try:
        reply = chat(messages)
    except Exception as e:
        print(f"LLM Error: {e}")
        reply = "I'm having trouble connecting to my system right now. Please try again later."
    
    return reply, session_state
