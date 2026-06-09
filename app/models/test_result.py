from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TestCase(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    expected_output: str
    actual_output: str
    metadata: Optional[Dict[str, Any]] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


class EvaluationResult(BaseModel):
    id: str = Field(..., alias="_id")
    test_case_id: str
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    passed: bool
    model_used: str
    threshold: float
    execution_time_ms: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


class TestRun(BaseModel):
    id: str = Field(..., alias="_id")
    run_name: str
    sprint_id: Optional[str] = None
    test_cases: List[str] = []
    results: List[str] = []
    summary: Dict[str, Any] = {}
    status: str = "pending"  # pending, running, completed, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
