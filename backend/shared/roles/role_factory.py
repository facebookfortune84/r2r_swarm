from typing import List, Dict, Any, Optional
from backend.shared.llm.groq_client import groq_client
from backend.shared.roles.models import RoleSpec, RoleDepartment, RoleSeniority
from backend.shared.tools.registry import registry
from backend.shared.db.session import get_session
import json
import logging

logger = logging.getLogger("role_factory")

class RoleFactory:
    def __init__(self):
        self.llm = groq_client

    async def simulate_role_interview(self, description: str) -> List[str]:
        """Propose clarifying questions based on the role request."""
        prompt = f"""
        You are an expert HR and Organizational Architect.
        The user wants to create a new AI role: "{description}"
        
        Before creating the Role Specification, propose 3-5 clarifying questions to better understand the role's requirements, seniority, and specific goals within the company.
        
        Output a valid JSON list of strings.
        """
        messages = [{"role": "user", "content": prompt}]
        response = await self.llm.chat_completion(messages, temperature=0.7)
        content = response["choices"][0]["message"]["content"]
        
        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            return json.loads(content)
        except Exception:
            return ["What are the primary goals for this role?", "What seniority level do you require?"]

    async def create_role_from_description(self, user_id: int, description: str) -> RoleSpec:
        # 1. Get available tools to suggest
        from backend.shared.tools.plugin_manager import plugin_manager
        available_tools = plugin_manager.list_tools()
        tool_descriptions = "
".join([f"- {t.id}: {t.description}" for t in available_tools])
        
        prompt = f"""
        You are an expert HR and Organizational Architect.
        Based on the following request: "{description}"
        
        Design a complete Role Specification (RoleSpec) for a software company agent.
        
        Available Departments: {", ".join([d.value for d in RoleDepartment])}
        Available Seniority: {", ".join([s.value for s in RoleSeniority])}
        
        Available Tools:
        {tool_descriptions}
        
        Output valid JSON with the following structure:
        {{
            "name": "Role Name",
            "department": "Department",
            "description": "Role Description",
            "seniority": "Seniority",
            "tool_ids": ["tool_id_1", "tool_id_2"],
            "playbook": "Markdown playbook describing step-by-step workflow...",
            "persona": {{
                "tone": "Professional/Friendly/Stern",
                "style": "Concise/Verbose",
                "risk_tolerance": "Low/High"
            }},
            "training_tags": ["tag1", "tag2"]
        }}
        """
        
        messages = [{"role": "user", "content": prompt}]
        response = await self.llm.chat_completion(messages, temperature=0.7, max_tokens=2000)
        content = response["choices"][0]["message"]["content"]
        
        # Parse JSON
        try:
            # Handle potential markdown fencing
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()
            
            data = json.loads(content)
            
            # Create RoleSpec object
            role = RoleSpec(
                user_id=user_id,
                name=data["name"],
                department=RoleDepartment(data["department"]),
                description=data["description"],
                seniority=RoleSeniority(data["seniority"]),
                tool_ids=data.get("tool_ids", []),
                playbook=data.get("playbook", ""),
                persona=data.get("persona", {}),
                training_tags=data.get("training_tags", [])
            )
            
            # Persist
            session_gen = get_session()
            session = next(session_gen)
            try:
                session.add(role)
                session.commit()
                session.refresh(role)
                return role
            finally:
                session.close()

        except Exception as e:
            logger.error(f"Failed to parse role spec: {e}")
            raise ValueError(f"Failed to generate role: {e}")

role_factory = RoleFactory()
