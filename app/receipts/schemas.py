from pydantic import BaseModel, Field
from datetime import datetime, date
from uuid import UUID
from typing import Optional, List
from decimal import Decimal


class ReceiptItemBase(BaseModel):
    item_name: str = Field(..., max_length=255)
    quantity: Decimal = Field(default=1, ge=0)
    unit_price: Optional[Decimal] = Field(None, ge=0)
    total_price: Decimal = Field(..., ge=0)


class ReceiptItemCreate(ReceiptItemBase):
    pass


class ReceiptItemResponse(ReceiptItemBase):
    id: UUID
    receipt_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReceiptCreate(BaseModel):
    merchant_name: str = Field(..., min_length=1, max_length=255)
    total_amount: Decimal = Field(..., ge=0)
    currency: str = Field(default="IDR", max_length=3)
    transaction_date: date
    category: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    ocr_text: Optional[str] = None
    ocr_confidence: Optional[Decimal] = Field(None, ge=0, le=1)
    image_base64: Optional[str] = None
    items: Optional[List[ReceiptItemCreate]] = []


class ReceiptUpdate(BaseModel):
    merchant_name: Optional[str] = Field(None, max_length=255)
    total_amount: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=3)
    transaction_date: Optional[date] = None
    category: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None
    items: Optional[List[ReceiptItemCreate]] = None


class ReceiptResponse(BaseModel):
    id: UUID
    user_id: UUID
    merchant_name: str
    total_amount: Decimal
    currency: str
    transaction_date: date
    category: Optional[str] = None
    notes: Optional[str] = None
    ocr_text: Optional[str] = None
    ocr_confidence: Optional[Decimal] = None
    image_path: Optional[str] = None
    image_url: Optional[str] = None
    is_edited: bool
    rag_indexed: bool
    created_at: datetime
    updated_at: datetime
    items: List[ReceiptItemResponse] = []
    
    class Config:
        from_attributes = True


class ReceiptListResponse(BaseModel):
    receipts: List[ReceiptResponse]
    total: int
    has_more: bool
