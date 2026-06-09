from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TestCaseInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    expected_output: str = Field(..., min_length=1)
    actual_output: str = Field(..., min_length=1)
    metadata: Optional[Dict[str, Any]] = {}


class TestRunInput(BaseModel):
    run_name: str = Field(..., min_length=1, max_length=200)
    sprint_id: Optional[str] = None
    test_cases: List[TestCaseInput]
    threshold: Optional[float] = Field(None, ge=0.0, le=1.0)
