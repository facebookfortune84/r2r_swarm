import stripe
from backend.shared.config.settings import settings
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger("stripe_service")
stripe.api_key = settings.STRIPE_API_KEY

class StripeService:
    def __init__(self):
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    async def list_products(self) -> List[Dict[str, Any]]:
        """List active products and their prices from Stripe."""
        try:
            products = stripe.Product.list(active=True, expand=["data.default_price"])
            result = []
            for p in products.data:
                price = p.default_price
                result.append({
                    "id": p.id,
                    "name": p.name,
                    "description": p.description,
                    "price_id": price.id if price else None,
                    "amount": price.unit_amount / 100 if price else 0,
                    "currency": price.currency if price else "usd",
                    "interval": price.recurring.interval if price and price.recurring else "one-time",
                    "metadata": p.metadata
                })
            return result
        except Exception as e:
            logger.error(f"Stripe list_products error: {e}")
            return []

    async def create_checkout_session(self, user_id: int, user_email: str, price_id: str) -> str:
        """Create a Stripe Checkout Session for a subscription."""
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{"price": price_id, "quantity": 1}],
                mode="subscription",
                success_url=f"{settings.FRONTEND_URL}/onboarding?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.FRONTEND_URL}/pricing",
                customer_email=user_email,
                metadata={"user_id": str(user_id)}
            )
            return session.url
        except Exception as e:
            logger.error(f"Stripe create_checkout_session error: {e}")
            raise e

    def construct_event(self, payload: bytes, sig_header: str) -> stripe.Event:
        """Verify and construct a Stripe Webhook Event."""
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, self.webhook_secret
            )
            return event
        except ValueError as e:
            # Invalid payload
            raise e
        except stripe.error.SignatureVerificationError as e:
            # Invalid signature
            raise e

stripe_service = StripeService()
