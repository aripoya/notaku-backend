from sqlalchemy import Column, String, Boolean, DateTime, Date, DECIMAL, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from ..database import Base


class Receipt(Base):
    __tablename__ = "receipts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Receipt Data
    merchant_name = Column(String(255), nullable=False)
    total_amount = Column(DECIMAL(12, 2), nullable=False)
    currency = Column(String(3), default="IDR")
    transaction_date = Column(Date, nullable=False, index=True)
    category = Column(String(100), index=True)
    notes = Column(Text)
    
    # OCR Data
    ocr_text = Column(Text)
    ocr_confidence = Column(DECIMAL(3, 2))
    
    # File Storage
    image_path = Column(String(500))
    image_url = Column(String(500))
    
    # Metadata
    is_edited = Column(Boolean, default=False)
    rag_indexed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    items = relationship("ReceiptItem", back_populates="receipt", cascade="all, delete-orphan")


class ReceiptItem(Base):
    __tablename__ = "receipt_items"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    receipt_id = Column(UUID(as_uuid=True), ForeignKey("receipts.id", ondelete="CASCADE"), nullable=False, index=True)
    
    item_name = Column(String(255), nullable=False)
    quantity = Column(DECIMAL(10, 2), default=1)
    unit_price = Column(DECIMAL(12, 2))
    total_price = Column(DECIMAL(12, 2), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    receipt = relationship("Receipt", back_populates="items")
