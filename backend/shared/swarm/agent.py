from typing import List, Dict, Any, Optional
from backend.shared.roles.models import RoleSpec
from backend.shared.llm.groq_client import groq_client
from backend.shared.tools.registry import registry
from backend.shared.db.session import get_session
import logging
import json

logger = logging.getLogger("agent")

class Agent:
    def __init__(self, role: RoleSpec, user_id: int):
        self.role = role
        self.user_id = user_id
        self.llm = groq_client
        self.history: List[Dict[str, str]] = []
        
        # Load persona prompt
        self.system_prompt = f"""
        You are {self.role.name}, working as a {self.role.seniority.value} {self.role.department.value}.
        
        Your Mission:
        {self.role.description}
        
        Your Playbook:
        {self.role.playbook}
        
        Persona:
        Tone: {self.role.persona.get("tone", "Professional")}
        Style: {self.role.persona.get("style", "Concise")}
        Risk Tolerance: {self.role.persona.get("risk_tolerance", "Medium")}
        
        Tools Available:
        {self.role.tool_ids}
        
        When executing tasks, use the available tools to gather information or perform actions.
        Always verify your work.
        """
        
        self.history.append({"role": "system", "content": self.system_prompt})

    async def run(self, task: str, max_steps: int = 10) -> str:
        self.history.append({"role": "user", "content": task})
        
        for _ in range(max_steps):
            # 1. Get completion from LLM
            # Construct tools for API call if supported, or rely on text parsing (ReAct).
            # Groq supports tool calling.
            tools_def = []
            for tid in self.role.tool_ids:
                tool = registry.get_tool(tid)
                if tool:
                    tools_def.append({
                        "type": "function",
                        "function": {
                            "name": tool.id,
                            "description": tool.description,
                            "parameters": tool.input_schema
                        }
                    })
            
            response = await self.llm.chat_completion(
                messages=self.history,
                tools=tools_def if tools_def else None,
                tool_choice="auto" if tools_def else None
            )
            
            message = response["choices"][0]["message"]
            self.history.append(message)
            
            # 2. Check for tool calls
            tool_calls = message.get("tool_calls")
            if tool_calls:
                for tool_call in tool_calls:
                    fn_name = tool_call["function"]["name"]
                    args = json.loads(tool_call["function"]["arguments"])
                    
                    logger.info(f"Agent {self.role.name} calling tool {fn_name} with {args}")
                    
                    # Execute tool
                    try:
                        result = await registry.execute_tool(fn_name, **args)
                        self.history.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": json.dumps(result)
                        })
                    except Exception as e:
                        self.history.append({
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": json.dumps({"error": str(e)})
                        })
                # Loop back to get interpretation of tool output
                continue
            
            # 3. If no tool calls, return final answer
            return message["content"]
            
        return "Task specific max steps reached without final answer."

    async def run_step(self, user_input: str) -> str:
        # For chat/interactive mode
        return await self.run(user_input, max_steps=1)
