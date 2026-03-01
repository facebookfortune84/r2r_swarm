from typing import List, Dict, Optional, Any
from backend.shared.tools.plugin_manager import plugin_manager
from backend.shared.tools.code_tools import code_tools
from backend.shared.tools.rag_tools import rag_tools
from backend.shared.tools.marketing_tools import marketing_tools
from backend.shared.tools.outreach_tools import outreach_tools
from backend.shared.tools.affiliate_tools import affiliate_tools
from backend.shared.tools.meta_tools import meta_tools
from backend.shared.tools.analytics_tools import analytics_tools
from backend.shared.tools.admin_tools import admin_tools
from backend.shared.tools.rag_teach_tools import rag_teach_tools
from backend.shared.tools.sales_outreach_tools import sales_outreach_tools
from backend.shared.tools.legal_tools import legal_tools
import logging

logger = logging.getLogger("tool_registry")

# Initialize and register all tools
def init_tools():
    all_tool_groups = [
        code_tools,
        rag_tools,
        marketing_tools,
        outreach_tools,
        affiliate_tools,
        meta_tools,
        analytics_tools,
        admin_tools,
        rag_teach_tools,
        sales_outreach_tools,
        legal_tools
    ]
    
    for group in all_tool_groups:
        plugin_manager.register_many(group)
    
    logger.info(f"Registry initialized with {len(plugin_manager.list_tools())} tools.")

# Global registry accessor
class ToolRegistryProxy:
    def get_tool(self, tool_id: str):
        return plugin_manager.get_tool(tool_id)
        
    def list_tools(self, category: Optional[str] = None):
        return plugin_manager.list_tools(category=category)
        
    async def execute_tool(self, tool_id: str, **kwargs):
        return await plugin_manager.execute_tool(tool_id, **kwargs)

registry = ToolRegistryProxy()
init_tools()
