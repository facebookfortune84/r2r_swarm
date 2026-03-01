from typing import Dict, List, Optional, Any, Type
from backend.shared.tools.base import Tool
import logging

logger = logging.getLogger("plugin_manager")

class PluginManager:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._categories: Dict[str, List[str]] = {}

    def register_tool(self, tool: Tool):
        if tool.id in self._tools:
            logger.warning(f"Tool {tool.id} already exists. Skipping registration.")
            return
        
        self._tools[tool.id] = tool
        
        # Track categories based on tags
        for tag in tool.tags:
            if tag not in self._categories:
                self._categories[tag] = []
            self._categories[tag].append(tool.id)
            
        logger.info(f"Registered tool: {tool.name} ({tool.id})")

    def register_many(self, tools: List[Tool]):
        for tool in tools:
            self.register_tool(tool)

    def get_tool(self, tool_id: str) -> Optional[Tool]:
        return self._tools.get(tool_id)

    def list_tools(self, category: Optional[str] = None) -> List[Tool]:
        if category:
            ids = self._categories.get(category, [])
            return [self._tools[tid] for tid in ids]
        return list(self._tools.values())

    async def execute_tool(self, tool_id: str, correlation_id: str = "SYSTEM", **kwargs) -> Any:
        tool = self.get_tool(tool_id)
        if not tool:
            raise ValueError(f"Tool {tool_id} not found.")
        
        logger.info(f"[{correlation_id}] Executing {tool_id} with args: {kwargs}")
        try:
            result = await tool.execute(**kwargs)
            return {
                "status": "success",
                "tool_id": tool_id,
                "correlation_id": correlation_id,
                "output": result
            }
        except Exception as e:
            logger.error(f"[{correlation_id}] Tool {tool_id} failed: {e}")
            return {
                "status": "error",
                "tool_id": tool_id,
                "correlation_id": correlation_id,
                "error": str(e)
            }

# Singleton plugin manager
plugin_manager = PluginManager()
