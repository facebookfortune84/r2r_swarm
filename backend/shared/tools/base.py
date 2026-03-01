from typing import Any, Callable, Dict, List, Optional
from pydantic import BaseModel, Field

class Tool(BaseModel):
    id: str
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    handler: Callable[..., Any]
    required_permissions: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)

    async def execute(self, **kwargs) -> Any:
        # Permission check could be here or in registry
        return await self.handler(**kwargs)
