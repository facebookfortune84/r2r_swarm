from typing import List, Dict, Optional, Any
from backend.shared.tools.base import Tool
from pydantic import BaseModel
from sqlmodel import Session, select
from backend.shared.db.session import engine
from backend.shared.outreach.models import Lead, Campaign, Sequence, SequenceStep, CampaignStatus, LeadStatus
from backend.shared.config.settings import settings
import datetime
import logging

logger = logging.getLogger("sales_outreach_tools")

# --- Models ---
class ProspectLeadRequest(BaseModel):
    query: str
    target_role: str
    user_id: int

class GenerateSequenceRequest(BaseModel):
    name: str
    steps: List[Dict[str, Any]]
    user_id: int

class LaunchCampaignRequest(BaseModel):
    name: str
    sequence_id: int
    lead_ids: List[int]
    user_id: int

# --- Handlers ---
async def prospect_lead(query: str, target_role: str, user_id: int):
    # Simulated lead generation logic
    return {
        "leads_found": 5,
        "sample": [
            {"name": "John Doe", "email": "john@example.com", "role": target_role},
            {"name": "Jane Smith", "email": "jane@example.com", "role": target_role}
        ]
    }

async def generate_sequence(name: str, steps: List[Dict[str, Any]], user_id: int):
    with Session(engine) as session:
        seq = Sequence(user_id=user_id, name=name)
        session.add(seq)
        session.commit()
        session.refresh(seq)
        
        for i, step in enumerate(steps):
            s = SequenceStep(
                sequence_id=seq.id,
                template_subject=step["subject"],
                template_body=step["body"],
                wait_days=step.get("wait_days", 1),
                step_order=i
            )
            session.add(s)
        
        session.commit()
        return {"id": seq.id, "name": seq.name, "step_count": len(steps)}

async def launch_campaign(name: str, sequence_id: int, lead_ids: List[int], user_id: int):
    with Session(engine) as session:
        campaign = Campaign(user_id=user_id, sequence_id=sequence_id, name=name, status=CampaignStatus.ACTIVE)
        session.add(campaign)
        session.commit()
        session.refresh(campaign)
        
        # Link leads to campaign
        from backend.shared.outreach.models import CampaignLead
        for lid in lead_ids:
            cl = CampaignLead(campaign_id=campaign.id, lead_id=lid)
            session.add(cl)
        
        session.commit()
        return {"id": campaign.id, "name": campaign.name, "status": "launched", "lead_count": len(lead_ids)}

# --- Tool Definitions ---
sales_outreach_tools = [
    Tool(
        id="prospect_lead",
        name="Lead Prospector",
        description="Search for potential leads based on specific queries and target roles.",
        input_schema=ProspectLeadRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=prospect_lead,
        tags=["sales", "outreach", "leads"]
    ),
    Tool(
        id="generate_sequence",
        name="Email Sequence Generator",
        description="Create a multi-step email sequence for outreach campaigns.",
        input_schema=GenerateSequenceRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=generate_sequence,
        tags=["sales", "outreach", "automation"]
    ),
    Tool(
        id="launch_campaign",
        name="Campaign Manager",
        description="Launch a new outreach campaign using a specific sequence and target leads.",
        input_schema=LaunchCampaignRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=launch_campaign,
        tags=["sales", "outreach", "ops"]
    )
]
