from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime

class ProductInfo(BaseModel):
    productName: str
    purchasedDate: Optional[str] = None
    warranty: Optional[str] = None
    description: Optional[str] = None
    # Allow extra fields if needed
    model_config = {"extra": "allow"}

class VerificationRequest(BaseModel):
    requestIdentifier: str = Field(default_factory=lambda: str(uuid4()))
    status: str = "pending" # pending, processing, thinking, completed, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    product_info: Dict[str, Any]
    image_filename: str
    result: Optional[Dict[str, Any]] = None

class VerificationResult(BaseModel):
    requestIdentifier: str
    productIdentifier: str = Field(default_factory=lambda: str(uuid4()))
    matchedStatus: bool
    description: str
