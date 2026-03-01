from sqlmodel import Session, select
from backend.shared.auth.models import User, License, LicenseStatus
from backend.shared.swarm.models import Task
from backend.shared.db.session import engine
import datetime
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger("licensing_service")

from backend.shared.licensing.config import PLAN_CONFIG, PlanID

class LicenseService:
    @staticmethod
    def get_user_license(user_id: int) -> Optional[License]:
        with Session(engine) as session:
            statement = select(License).where(License.user_id == user_id)
            return session.exec(statement).first()

    @staticmethod
    def check_limit(user_id: int, limit_key: str) -> bool:
        """Check if a specific limit is reached for the user based on their plan config."""
        with Session(engine) as session:
            license = session.exec(select(License).where(License.user_id == user_id)).first()
            
            # Default Trial limits if no license exists or not active
            if not license or license.status != LicenseStatus.ACTIVE:
                config = PLAN_CONFIG[PlanID.STARTER] # Assume starter limits for trial
                limit = config["limits"].get(limit_key, 0)
            else:
                # We trust the limits stored in the License object (populated from config on update)
                limit = license.limits.get(limit_key, 0)

            if limit_key == "max_daily_tasks":
                since = datetime.datetime.utcnow() - datetime.timedelta(days=1)
                count = session.exec(select(Task).where(Task.user_id == user_id, Task.created_at >= since)).all()
                return len(count) < limit
            
            return True

    @staticmethod
    def update_license_from_stripe(stripe_customer_id: str, plan_name: str, status: LicenseStatus, metadata: Dict[str, Any]):
        """Update or create a license using the centralized PLAN_CONFIG."""
        user_id = metadata.get("user_id")
        if not user_id:
            logger.error("User ID missing from Stripe metadata.")
            return

        # Map plan_name to PlanID enum
        try:
            plan_id = PlanID(plan_name.lower())
        except ValueError:
            plan_id = PlanID.STARTER

        config = PLAN_CONFIG[plan_id]

        with Session(engine) as session:
            license = session.exec(select(License).where(License.user_id == int(user_id))).first()
            
            if not license:
                license = License(
                    user_id=int(user_id),
                    plan=plan_id.value,
                    status=status,
                    limits=config["limits"],
                    valid_to=datetime.datetime.utcnow() + datetime.timedelta(days=30)
                )
            else:
                license.plan = plan_id.value
                license.status = status
                license.limits = config["limits"]
                license.updated_at = datetime.datetime.utcnow()
            
            session.add(license)
            session.commit()
            logger.info(f"License synced for user {user_id}: {plan_id.value}")

license_service = LicenseService()
