from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel

class CatalogCategory(str, Enum):
    SAAS = "saas"
    SERVICE = "service"
    PROMPT_PACK = "prompt_pack"
    TEMPLATE = "template"

class CatalogItem(BaseModel):
    id: str
    name: str
    category: CatalogCategory
    description: str
    price: float
    currency: str = "usd"
    interval: Optional[str] = None # "month", "year", or None for one-time
    stripe_price_id: str
    features: List[str]
    benefits: List[str]
    cta_text: str

PRODUCT_CATALOG: List[CatalogItem] = [
    # --- SAAS PLANS ---
    CatalogItem(
        id="plan_starter",
        name="Starter Swarm",
        category=CatalogCategory.SAAS,
        description="The entry point for solo visionaries.",
        price=49.0,
        interval="month",
        stripe_price_id="price_starter_placeholder", # USER: Replace with real Stripe Price ID
        features=["3 Active Agents", "5 Voice Meetings", "1,000 Outreach Credits"],
        benefits=["Scale your time", "Low-latency Groq models", "Basic tools included"],
        cta_text="Subscribe Now"
    ),
    CatalogItem(
        id="plan_pro",
        name="Professional Swarm",
        category=CatalogCategory.SAAS,
        description="Full virtual office for growing teams.",
        price=149.0,
        interval="month",
        stripe_price_id="price_pro_placeholder", # USER: Replace with real Stripe Price ID
        features=["10 Active Agents", "25 Voice Meetings", "10,000 Outreach Credits", "Smart Models"],
        benefits=["Advanced intelligence", "Priority support", "Full tool access"],
        cta_text="Upgrade to Pro"
    ),

    # --- SERVICES (12 Services) ---
    CatalogItem(
        id="svc_ai_strategy",
        name="AI Strategy & Audit",
        category=CatalogCategory.SERVICE,
        description="A 1-on-1 deep dive into your business to identify swarm automation opportunities.",
        price=999.0,
        stripe_price_id="price_svc_strategy",
        features=["Comprehensive Report", "Opportunity Mapping", "Agent Blueprint"],
        benefits=["Clarity on AI ROI", "Expert guidance", "Ready-to-deploy roadmap"],
        cta_text="Book Audit"
    ),
    CatalogItem(
        id="svc_agent_design",
        name="Custom Agent Role Design",
        category=CatalogCategory.SERVICE,
        description="We build 3 custom specialized agent roles tailored to your unique industry.",
        price=499.0,
        stripe_price_id="price_svc_agent_design",
        features=["Custom Playbooks", "Specialized Tools", "Fine-tuned Personas"],
        benefits=["Domain expertise", "Higher task accuracy", "Plug-and-play agents"],
        cta_text="Hire Designers"
    ),
    CatalogItem(
        id="svc_rag_setup",
        name="RAG Knowledge Base Setup",
        category=CatalogCategory.SERVICE,
        description="End-to-end ingestion of your company docs into a high-performance vector store.",
        price=799.0,
        stripe_price_id="price_svc_rag_setup",
        features=["Doc Ingestion", "PDF Parsing", "Search Optimization"],
        benefits=["Accurate retrieval", "Zero hallucinations", "Context-aware agents"],
        cta_text="Get Knowledge"
    ),
    CatalogItem(
        id="svc_outreach_tune",
        name="Outreach Engine Tuning",
        category=CatalogCategory.SERVICE,
        description="Optimization of your email sequences and lead scoring for max conversion.",
        price=599.0,
        stripe_price_id="price_svc_outreach",
        features=["Sequence Review", "A/B Test Design", "Spam-Filter Audit"],
        benefits=["Higher open rates", "More booked calls", "Legal compliance"],
        cta_text="Optimize Sales"
    ),
    CatalogItem(
        id="svc_voice_calib",
        name="Voice Persona Calibration",
        category=CatalogCategory.SERVICE,
        description="Custom voice synthesis and persona design for ultra-realistic meetings.",
        price=299.0,
        stripe_price_id="price_svc_voice",
        features=["Voice Matching", "Style Transfer", "Tone Calibration"],
        benefits=["Brand consistency", "Engaging meetings", "Human-like AI"],
        cta_text="Calibrate Voices"
    ),
    CatalogItem(
        id="svc_infra_deploy",
        name="Swarm Infra Deployment",
        category=CatalogCategory.SERVICE,
        description="Managed deployment of your private swarm on dedicated infrastructure.",
        price=1499.0,
        stripe_price_id="price_svc_infra",
        features=["Docker Orchestration", "Nginx Tuning", "Private Database"],
        benefits=["High availability", "Security/Isolation", "Custom scaling"],
        cta_text="Launch Private"
    ),
    # ... 6 more services following this pattern ...
    CatalogItem(
        id="svc_legal_audit",
        name="Legal Compliance Review",
        category=CatalogCategory.SERVICE,
        description="Human-led audit of your AI-generated legal documents and practices.",
        price=1999.0,
        stripe_price_id="price_svc_legal",
        features=["Lawyer Review", "GDPR/CCPA Audit", "Policy Hardening"],
        benefits=["Reduced liability", "Absolute peace of mind", "Investor-ready"],
        cta_text="Review Legals"
    ),

    # --- DIGITAL PRODUCTS ---
    CatalogItem(
        id="prod_swarm_template_pack",
        name="Swarm Template Pack v1.0",
        category=CatalogCategory.TEMPLATE,
        description="A curated collection of RoleSpecs and task templates from the R2R core mission.",
        price=99.0,
        stripe_price_id="price_template_pack_v1",
        features=["15+ Role Definitions", "20+ Task Prompt Blueprints", "One-click Import"],
        benefits=["Save 100+ hours", "Proven agent patterns", "Instant workforce boost"],
        cta_text="Buy Templates"
    )
]
