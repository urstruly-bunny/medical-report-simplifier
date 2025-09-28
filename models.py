# models.py
from pydantic import BaseModel, Field
from typing import List, Optional

# This is a dependency for NormalizedTest
class ReferenceRange(BaseModel):
    low: float
    high: float

# This is a dependency for FinalOutput
class NormalizedTest(BaseModel):
    name: str
    value: float
    unit: str
    status: str
    ref_range: ReferenceRange

# This is the class your main.py is looking for
class FinalOutput(BaseModel):
    tests: List[NormalizedTest]
    summary: str
    status: str = "ok"

# This class is also used in your response_model
class ErrorOutput(BaseModel):
    status: str = "unprocessed"
    reason: str

