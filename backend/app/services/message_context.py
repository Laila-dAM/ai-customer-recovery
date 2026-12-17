
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Automation,
    Conversation,
    FollowUp,
    Lead,
    Message,
)


def build_message_context(
    db: Session,
    follow_up_id: int,
) -> dict:
    """
    Build the customer and automation context
    required for AI message generation.
    """

    follow_up = db.get(FollowUp, follow_up_id)

    if follow_up is None:
        raise ValueError("Follow-up not found")

    automation = db.get(Automation, follow_up.automation_id)
    lead = db.get(Lead, follow_up.lead_id)
    conversation = db.get(Conversation, follow_up.conversation_id)

    if automation is None:
        raise ValueError("Automation not found")

    if lead is None:
        raise ValueError("Lead not found")

    if conversation is None:
        raise ValueError("Conversation not found")

    if conversation.lead_id != lead.id:
        raise ValueError("Conversation does not belong to lead")

    if conversation.company_id != lead.company_id:
        raise ValueError("Lead and conversation belong to different companies")

    if automation.company_id != lead.company_id:
        raise ValueError("Automation and lead belong to different companies")

    statement = (
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc(), Message.id.asc())
    )

    messages = db.scalars(statement).all()

    last_message = messages[-1] if messages else None

    return {
        "customer": {
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "status": lead.status,
        },
        "conversation": {
            "id": conversation.id,
            "channel": conversation.channel,
            "status": conversation.status,
            "last_interaction": (
                last_message.created_at.isoformat()
                if last_message
                else None
            ),
            "messages": [
                {
                    "sender": message.sender,
                    "direction": message.direction,
                    "content": message.content,
                    "created_at": message.created_at.isoformat(),
                }
                for message in messages
            ],
        },
        "automation": {
            "name": automation.name,
            "objective": automation.objective,
            "tone": automation.tone,
            "max_attempts": automation.max_attempts,
        },
        "follow_up": {
            "id": follow_up.id,
            "attempt": follow_up.attempt,
            "status": follow_up.status,
            "scheduled_at": follow_up.scheduled_at.isoformat(),
        },
    }
