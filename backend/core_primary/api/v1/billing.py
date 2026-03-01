from fastapi import APIRouter, Depends, HTTPException, Request
from backend.shared.licensing.catalog_config import PRODUCT_CATALOG, CatalogCategory, CatalogItem
from typing import List, Dict, Any, Optional

router = APIRouter()

@router.get("/catalog", response_model=List[CatalogItem])
async def get_catalog(category: Optional[CatalogCategory] = None):
    """Returns the full or filtered product catalog."""
    if category:
        return [item for item in PRODUCT_CATALOG if item.category == category]
    return PRODUCT_CATALOG

class CreateCheckoutRequest(BaseModel):
    price_id: str

@router.get("/products", response_model=List[Dict[str, Any]])
async def list_products():
    """Returns a list of products and prices from Stripe."""
    return await stripe_service.list_products()

@router.post("/checkout/session")
async def create_checkout_session(request: CreateCheckoutRequest, current_user: User = Depends(get_current_user)):
    """Creates a Stripe Checkout Session for the current user."""
    try:
        checkout_url = await stripe_service.create_checkout_session(
            user_id=current_user.id,
            user_email=current_user.email,
            price_id=request.price_id
        )
        return {"checkout_url": checkout_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
