from fastapi import APIRouter, Request, Header, HTTPException
from backend.shared.licensing.stripe_service import stripe_service
from backend.shared.licensing.service import license_service, LicenseStatus
import logging
import json

router = APIRouter()
logger = logging.getLogger("webhooks_api")

@router.post("/stripe")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    """Handle Stripe Webhook Events."""
    if not stripe_signature:
        raise HTTPException(status_code=400, detail="Stripe signature missing")
    
    payload = await request.body()
    try:
        event = stripe_service.construct_event(payload, stripe_signature)
    except Exception as e:
        logger.error(f"Stripe Signature Verification failed: {e}")
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event.get("type")
    logger.info(f"Received Stripe Event: {event_type}")

    if event_type == "checkout.session.completed":
        session = event.data.object
        # Extract user_id and plan info from metadata
        user_id = session.metadata.get("user_id")
        # In a real app, you'd get the actual product/plan from line items
        # or price_id mapping. For the prototype, assume 'Starter' for now.
        plan_name = "starter" # Default or extract from Price ID mapping
        
        license_service.update_license_from_stripe(
            stripe_customer_id=session.customer,
            plan_name=plan_name,
            status=LicenseStatus.ACTIVE,
            metadata=session.metadata
        )
        
    elif event_type == "customer.subscription.deleted":
        subscription = event.data.object
        # Update license to CANCELLED
        # You'd need a mapping from customer_id to user_id or a search in DB.
        # For prototype, log and handle if user_id is in metadata.
        pass

    elif event_type == "invoice.payment_failed":
        # Handle payment failure
        pass

    return {"status": "success"}
