from typing import Dict, Any, List
from enum import Enum

class PlanID(str, Enum):
    STARTER = "starter"
    PRO = "pro"
    AGENCY = "agency"
    ENTERPRISE = "enterprise"

PLAN_CONFIG: Dict[PlanID, Dict[str, Any]] = {
    PlanID.STARTER: {
        "name": "Starter Swarm",
        "price_monthly": 49,
        "price_annual_monthly": 39,
        "limits": {
            "max_agents": 3,
            "max_meetings_monthly": 5,
            "max_daily_tasks": 20,
            "rag_storage_mb": 500,
            "max_outreach_monthly": 1000
        },
        "features": ["Groq Fast Models", "Basic Tool Registry", "Email Support", "1 Workspace"],
        "premium_features": []
    },
    PlanID.PRO: {
        "name": "Professional Swarm",
        "price_monthly": 149,
        "price_annual_monthly": 119,
        "limits": {
            "max_agents": 10,
            "max_meetings_monthly": 25,
            "max_daily_tasks": 100,
            "rag_storage_mb": 5000,
            "max_outreach_monthly": 10000
        },
        "features": ["Groq Smart Models", "Full Tool Registry", "Voice Meetings (ElevenLabs)", "Priority Support", "3 Workspaces"],
        "premium_features": ["voice_meetings", "affiliate_dashboard"]
    },
    PlanID.AGENCY: {
        "name": "Agency Swarm",
        "price_monthly": 499,
        "price_annual_monthly": 399,
        "limits": {
            "max_agents": 50,
            "max_meetings_monthly": 100,
            "max_daily_tasks": 1000,
            "rag_storage_mb": 50000,
            "max_outreach_monthly": 100000
        },
        "features": ["Multi-Client Workspaces", "Custom Agent Roles", "White-label Reports", "Dedicated Success Manager", "Unlimited Workspaces"],
        "premium_features": ["voice_meetings", "affiliate_dashboard", "role_factory_interview", "template_marketplace"]
    },
    PlanID.ENTERPRISE: {
        "name": "Enterprise Swarm",
        "price_monthly": 1999,
        "price_annual_monthly": 1599,
        "limits": {
            "max_agents": 500,
            "max_meetings_monthly": 9999,
            "max_daily_tasks": 99999,
            "rag_storage_mb": 1000000,
            "max_outreach_monthly": 1000000
        },
        "features": ["SLA Guarantee", "On-premise RAG Support", "Custom Integrations", "Audit Logs", "Red-team Core Access"],
        "premium_features": ["voice_meetings", "affiliate_dashboard", "role_factory_interview", "template_marketplace", "red_team_access"]
    }
}
