from typing import List, Literal,Optional
from typing_extensions import TypedDict
from pydantic import BaseModel
from langchain_core.documents import Document

class RouteDecision(BaseModel):
    route: Literal["kb","direct"]

class EvidenceGrade(BaseModel):
    grade: Literal["good","weak"]

class AgentState(TypedDict):
    question:str
    current_query:str
    kb_docs: List[Document]
    web_results:str
    web_grade:str
    answer:str
    source_used:str
    retry_count:int
    kb_grade: str
    trace: List[str]

