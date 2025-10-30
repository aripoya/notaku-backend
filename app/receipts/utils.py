import httpx
from ..config import settings
from .models import Receipt


async def index_receipt_in_rag(receipt: Receipt) -> bool:
    """
    Index receipt in RAG service for AI chat functionality
    
    Args:
        receipt: Receipt model instance
    
    Returns:
        bool: True if indexing successful, False otherwise
    """
    
    rag_data = {
        "receipt_id": str(receipt.id),
        "user_id": str(receipt.user_id),
        "merchant": receipt.merchant_name,
        "total": float(receipt.total_amount),
        "currency": receipt.currency,
        "date": receipt.transaction_date.isoformat(),
        "category": receipt.category,
        "notes": receipt.notes,
        "ocr_text": receipt.ocr_text
    }
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{settings.RAG_SERVICE_URL}/index/receipt",
                json=rag_data
            )
            
            if response.status_code == 200:
                return True
            else:
                print(f"RAG indexing failed with status {response.status_code}: {response.text}")
                return False
                
    except httpx.TimeoutException:
        print("RAG indexing timeout")
        return False
    except Exception as e:
        print(f"RAG indexing error: {str(e)}")
        return False


async def delete_receipt_from_rag(receipt_id: str, user_id: str) -> bool:
    """
    Delete receipt from RAG service index
    
    Args:
        receipt_id: UUID of the receipt
        user_id: UUID of the user
    
    Returns:
        bool: True if deletion successful, False otherwise
    """
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.delete(
                f"{settings.RAG_SERVICE_URL}/index/receipt/{receipt_id}",
                params={"user_id": user_id}
            )
            
            return response.status_code in [200, 204]
                
    except Exception as e:
        print(f"RAG deletion error: {str(e)}")
        return False
