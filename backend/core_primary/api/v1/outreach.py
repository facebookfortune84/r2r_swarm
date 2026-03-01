from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.outreach.models import Lead, Campaign, LeadStatus, CampaignStatus
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from pydantic import BaseModel

router = APIRouter()

class LeadCreate(BaseModel):
    name: str
    company: str
    email: str
    role: str
    website: str

class CampaignCreate(BaseModel):
    name: str
    sequence_id: int

@router.post("/leads", response_model=Lead)
def create_lead(request: LeadCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    lead = Lead(user_id=current_user.id, **request.dict())
    session.add(lead)
    session.commit()
    session.refresh(lead)
    return lead

@router.get("/leads", response_model=List[Lead])
def list_leads(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    leads = session.exec(select(Lead).where(Lead.user_id == current_user.id)).all()
    return leads

@router.post("/campaigns", response_model=Campaign)
def create_campaign(request: CampaignCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    campaign = Campaign(user_id=current_user.id, **request.dict())
    session.add(campaign)
    session.commit()
    session.refresh(campaign)
    return campaign

@router.get("/unsubscribe")
def unsubscribe_lead(email: str, token: Optional[str] = None, session: Session = Depends(get_session)):
    """Public endpoint to unsubscribe a lead."""
    statement = select(Lead).where(Lead.email == email)
    lead = session.exec(statement).first()
    
    if lead:
        lead.unsubscribed = True
        lead.status = LeadStatus.UNSUBSCRIBED
        session.add(lead)
        
        # Increment unsubscribe count for all active campaigns this lead is in
        from backend.shared.outreach.models import CampaignLead
        campaign_leads = session.exec(select(CampaignLead).where(CampaignLead.lead_id == lead.id)).all()
        for cl in campaign_leads:
            campaign = session.get(Campaign, cl.campaign_id)
            if campaign:
                campaign.unsubscribe_count += 1
                session.add(campaign)
        
        session.commit()
    return {"status": "unsubscribed", "message": f"Email {email} has been removed from our list."}

@router.get("/campaigns", response_model=List[Campaign])
def list_campaigns(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    campaigns = session.exec(select(Campaign).where(Campaign.user_id == current_user.id)).all()
    return campaigns

@router.post("/campaigns/{id}/start")
def start_campaign(id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    campaign = session.get(Campaign, id)
    if not campaign or campaign.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    campaign.status = CampaignStatus.ACTIVE
    campaign.start_date = datetime.utcnow()
    session.add(campaign)
    session.commit()
    
    return {"status": "started", "campaign_id": campaign.id}

class SequenceCreate(BaseModel):
    name: str
    description: Optional[str] = None

@router.post("/sequences", response_model=Sequence)
def create_sequence(request: SequenceCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    sequence = Sequence(user_id=current_user.id, **request.dict())
    session.add(sequence)
    session.commit()
    session.refresh(sequence)
    return sequence

@router.get("/sequences", response_model=List[Sequence])
def list_sequences(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    sequences = session.exec(select(Sequence).where(Sequence.user_id == current_user.id)).all()
    return sequences

@router.post("/leads/import")
async def import_leads_csv(file: UploadFile = File(...), current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    import csv
    import io
    content = await file.read()
    f = io.StringIO(content.decode("utf-8"))
    reader = csv.DictReader(f)
    
    leads_imported = 0
    for row in reader:
        lead = Lead(
            user_id=current_user.id,
            name=row.get("name", "Unknown"),
            email=row.get("email"),
            company=row.get("company"),
            role=row.get("role"),
            website=row.get("website")
        )
        if lead.email:
            session.add(lead)
            leads_imported += 1
    
    session.commit()
    return {"status": "success", "leads_imported": leads_imported}
