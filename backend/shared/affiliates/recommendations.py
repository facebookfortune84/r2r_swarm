from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class AffiliateRecommendation(BaseModel):
    id: str
    target_pattern: str # Regex or substring to match discovered links
    name: str
    who_its_for: str
    why_useful: str
    complement_swarm: str
    icon: str # Lucide icon name

# Curated metadata for known affiliate partners found on realmstoriches.xyz
RECOMMENDED_PARTNERS: List[AffiliateRecommendation] = [
    AffiliateRecommendation(
        id="rec_groq",
        target_pattern="groq",
        name="Groq Cloud",
        who_its_for="Developers requiring ultra-low latency inference.",
        why_useful="The world's fastest LLM provider, powering our real-time swarm logic.",
        complement_swarm="Required for the high-speed 'Smart' and 'Fast' agent transitions.",
        icon="Zap"
    ),
    AffiliateRecommendation(
        id="rec_elevenlabs",
        target_pattern="elevenlabs",
        name="ElevenLabs",
        who_its_for="Visionaries building interactive voice-first experiences.",
        why_useful="Industry-leading TTS with realistic personas and low-latency streaming.",
        complement_swarm="Powers the 'Voice Meeting' and 'Barge-In' flagship features.",
        icon="Mic"
    ),
    AffiliateRecommendation(
        id="rec_stripe",
        target_pattern="stripe",
        name="Stripe Atlas",
        who_its_for="Solo founders launching a formal business entity.",
        why_useful="The gold standard for global payments and entity incorporation.",
        complement_swarm="Essential for scaling your swarm's monetization and licensing.",
        icon="CreditCard"
    ),
    AffiliateRecommendation(
        id="rec_digitalocean",
        target_pattern="digitalocean",
        name="DigitalOcean",
        who_its_for="DevOps engineers needing reliable, scalable cloud hosting.",
        why_useful="Simplified infrastructure for running Dockerized swarm cores.",
        complement_swarm="The ideal host for your private, secondary Red-Team core.",
        icon="Cloud"
    ),
    AffiliateRecommendation(
        id="rec_legalzoom",
        target_pattern="legalzoom",
        name="LegalZoom",
        who_its_for="Founders needing professional legal review of AI documents.",
        why_useful="Verified legal templates and human-led compliance audits.",
        complement_swarm="Complements our 'Legal Review Swarm' with human-verified finality.",
        icon="Shield"
    ),
    # Add more partners based on the 14 links identified
]

def enrich_link_with_recommendation(url: str) -> Optional[AffiliateRecommendation]:
    for partner in RECOMMENDED_PARTNERS:
        if partner.target_pattern.lower() in url.lower():
            return partner
    return None
