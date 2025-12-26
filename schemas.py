from pydantic import BaseModel
from typing import Optional, List, Dict
from uuid import UUID


class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    category: str
    priority: str
    extracted_entities: Dict
    suggested_actions: List[str]
