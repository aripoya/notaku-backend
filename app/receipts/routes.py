from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from datetime import date
from uuid import UUID
from ..database import get_db
from ..auth.models import User
from ..auth.utils import get_current_active_user
from ..storage.s3 import storage
from .models import Receipt, ReceiptItem
from .schemas import (
    ReceiptCreate, 
    ReceiptUpdate, 
    ReceiptResponse, 
    ReceiptListResponse
)
from .utils import index_receipt_in_rag

router = APIRouter(prefix="/receipts", tags=["Receipts"])


@router.post("", response_model=ReceiptResponse, status_code=status.HTTP_201_CREATED)
async def create_receipt(
    receipt_data: ReceiptCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new receipt"""
    
    # Create receipt
    new_receipt = Receipt(
        user_id=current_user.id,
        merchant_name=receipt_data.merchant_name,
        total_amount=receipt_data.total_amount,
        currency=receipt_data.currency,
        transaction_date=receipt_data.transaction_date,
        category=receipt_data.category,
        notes=receipt_data.notes,
        ocr_text=receipt_data.ocr_text,
        ocr_confidence=receipt_data.ocr_confidence
    )
    
    db.add(new_receipt)
    db.flush()  # Get receipt ID
    
    # Upload image if provided
    if receipt_data.image_base64:
        try:
            image_path, image_url = storage.upload_receipt_image(
                str(current_user.id),
                str(new_receipt.id),
                receipt_data.image_base64
            )
            new_receipt.image_path = image_path
            new_receipt.image_url = image_url
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload image: {str(e)}"
            )
    
    # Add receipt items
    if receipt_data.items:
        for item_data in receipt_data.items:
            receipt_item = ReceiptItem(
                receipt_id=new_receipt.id,
                item_name=item_data.item_name,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                total_price=item_data.total_price
            )
            db.add(receipt_item)
    
    db.commit()
    db.refresh(new_receipt)
    
    # Index in RAG service (async, non-blocking)
    try:
        await index_receipt_in_rag(new_receipt)
        new_receipt.rag_indexed = True
        db.commit()
    except Exception as e:
        print(f"Failed to index receipt in RAG: {str(e)}")
    
    return ReceiptResponse.model_validate(new_receipt)


@router.get("", response_model=ReceiptListResponse)
async def list_receipts(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List receipts with filtering and pagination"""
    
    # Build query
    query = db.query(Receipt).filter(Receipt.user_id == current_user.id)
    
    # Apply filters
    if category:
        query = query.filter(Receipt.category == category)
    
    if start_date:
        query = query.filter(Receipt.transaction_date >= start_date)
    
    if end_date:
        query = query.filter(Receipt.transaction_date <= end_date)
    
    # Get total count
    total = query.count()
    
    # Apply pagination and order
    receipts = query.order_by(Receipt.transaction_date.desc()).offset(offset).limit(limit).all()
    
    has_more = (offset + limit) < total
    
    return ReceiptListResponse(
        receipts=[ReceiptResponse.model_validate(r) for r in receipts],
        total=total,
        has_more=has_more
    )


@router.get("/{receipt_id}", response_model=ReceiptResponse)
async def get_receipt(
    receipt_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific receipt"""
    
    receipt = db.query(Receipt).filter(
        and_(Receipt.id == receipt_id, Receipt.user_id == current_user.id)
    ).first()
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found"
        )
    
    return ReceiptResponse.model_validate(receipt)


@router.put("/{receipt_id}", response_model=ReceiptResponse)
async def update_receipt(
    receipt_id: UUID,
    receipt_data: ReceiptUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a receipt"""
    
    receipt = db.query(Receipt).filter(
        and_(Receipt.id == receipt_id, Receipt.user_id == current_user.id)
    ).first()
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found"
        )
    
    # Update fields
    update_data = receipt_data.model_dump(exclude_unset=True, exclude={'items'})
    for field, value in update_data.items():
        setattr(receipt, field, value)
    
    receipt.is_edited = True
    
    # Update items if provided
    if receipt_data.items is not None:
        # Delete existing items
        db.query(ReceiptItem).filter(ReceiptItem.receipt_id == receipt_id).delete()
        
        # Add new items
        for item_data in receipt_data.items:
            receipt_item = ReceiptItem(
                receipt_id=receipt.id,
                item_name=item_data.item_name,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                total_price=item_data.total_price
            )
            db.add(receipt_item)
    
    db.commit()
    db.refresh(receipt)
    
    # Re-index in RAG service
    try:
        await index_receipt_in_rag(receipt)
    except Exception as e:
        print(f"Failed to re-index receipt in RAG: {str(e)}")
    
    return ReceiptResponse.model_validate(receipt)


@router.delete("/{receipt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_receipt(
    receipt_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a receipt"""
    
    receipt = db.query(Receipt).filter(
        and_(Receipt.id == receipt_id, Receipt.user_id == current_user.id)
    ).first()
    
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found"
        )
    
    # Delete image from storage
    if receipt.image_path:
        try:
            storage.delete_receipt_image(receipt.image_path)
        except Exception as e:
            print(f"Failed to delete image: {str(e)}")
    
    # Delete receipt (cascade will delete items)
    db.delete(receipt)
    db.commit()
    
    return None
