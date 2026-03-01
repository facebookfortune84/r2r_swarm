from typing import List, Dict, Optional, Any
from backend.shared.swarm.agent import Agent
from backend.shared.roles.models import RoleSpec, RoleSeniority, RoleDepartment
from backend.shared.swarm.models import Task
from backend.shared.llm.groq_client import groq_client
from backend.shared.db.session import get_session
from sqlmodel import select
import asyncio
import logging

logger = logging.getLogger("swarm_engine")

class SovereignSwarm:
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.llm = groq_client
        self.active_agents: Dict[int, Agent] = {}

    async def get_agent(self, role_id: int) -> Optional[Agent]:
        if role_id in self.active_agents:
            return self.active_agents[role_id]
        
        session_gen = get_session()
        session = next(session_gen)
        try:
            role = session.get(RoleSpec, role_id)
            if not role:
                return None
            agent = Agent(role, self.user_id)
            self.active_agents[role_id] = agent
            return agent
        finally:
            session.close()

    async def run_meeting(self, task: Task, role_ids: List[int]) -> str:
        """Meeting Mode: Agents interact in a single context."""
        agents = []
        for rid in role_ids:
            a = await self.get_agent(rid)
            if a: agents.append(a)
        
        if not agents:
            return "No agents available for meeting."

        context = f"TASK GOAL: {task.goal}\nDESCRIPTION: {task.description}\nCONSTRAINTS: {task.constraints}\n\nMEETING START.\n"
        meeting_log = []
        
        # Simple turn-taking
        for round in range(2): # 2 rounds of discussion
            for agent in agents:
                prompt = f"{context}\n\nIt is your turn, {agent.role.name}. Provide your input or take action."
                response = await agent.run(prompt, max_steps=3)
                entry = {"role": agent.role.name, "content": response, "round": round}
                meeting_log.append(entry)
                context += f"\n{agent.role.name}: {response}\n"
        
        # Save log to task
        task.meeting_log = meeting_log
        
        # Final synthesis by a lead or first agent
        lead_agent = agents[0]
        final_result = await lead_agent.run(f"{context}\n\nSummarize the final outcome and technical/marketing plan based on the discussion above.", max_steps=2)
        return final_result

    async def validate_action(self, action_description: str, proposer_role: str) -> bool:
        """Critical Action Validation: Multi-agent review."""
        # Find a "Validator" or "Lead" role for the user
        session_gen = get_session()
        session = next(session_gen)
        try:
            validator_role = session.exec(select(RoleSpec).where(
                RoleSpec.user_id == self.user_id,
                RoleSpec.seniority == RoleSeniority.DIRECTOR # Or Lead/VP
            )).first()
            
            if not validator_role:
                # Fallback to any senior role
                validator_role = session.exec(select(RoleSpec).where(
                    RoleSpec.user_id == self.user_id,
                    RoleSpec.seniority == RoleSeniority.SENIOR
                )).first()
            
            if not validator_role:
                return True # No validator found, risky but allows progress for solo swarms
            
            validator_agent = Agent(validator_role, self.user_id)
            prompt = f"As a validator, review this proposed action by {proposer_role}: '{action_description}'. Do you approve? Answer ONLY 'APPROVED' or 'REJECTED: [reason]'."
            resp = await validator_agent.run(prompt, max_steps=1)
            return "APPROVED" in resp.upper()
        finally:
            session.close()

    async def execute_task(self, task: Task):
        # 1. Map requested roles to actual role IDs
        session_gen = get_session()
        session = next(session_gen)
        role_ids = []
        try:
            for role_name in task.requested_roles:
                role = session.exec(select(RoleSpec).where(
                    RoleSpec.user_id == self.user_id,
                    RoleSpec.name.ilike(f"%{role_name}%")
                )).first()
                if role: role_ids.append(role.id)
            
            if not role_ids and task.role_id:
                role_ids = [task.role_id]
        finally:
            session.close()

        # 2. Decide: Single Agent or Meeting
        if len(role_ids) > 1:
            task.result = await self.run_meeting(task, role_ids)
        else:
            agent = await self.get_agent(role_ids[0] if role_ids else task.role_id)
            if agent:
                task.result = await agent.run(f"GOAL: {task.goal}\nDESCRIPTION: {task.description}\nCONSTRAINTS: {task.constraints}")
            else:
                task.error = "No agent found for task."

swarm_engine_factory = lambda user_id: SovereignSwarm(user_id)

