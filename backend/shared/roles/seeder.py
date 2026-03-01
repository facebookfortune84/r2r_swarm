from sqlmodel import Session, select
from backend.shared.roles.models import RoleSpec
from backend.shared.roles.definitions import DEFAULT_ROLES
from backend.shared.db.session import engine
import logging

logger = logging.getLogger("role_seeder")

class RoleSeeder:
    @staticmethod
    def seed(user_id: int = 1):
        """Seeds default roles for a given user if they don't exist."""
        with Session(engine) as session:
            for role_data in DEFAULT_ROLES:
                # Check if role with this name exists for the user
                statement = select(RoleSpec).where(
                    RoleSpec.user_id == user_id,
                    RoleSpec.name == role_data["name"]
                )
                existing = session.exec(statement).first()
                
                if not existing:
                    logger.info(f"Seeding default role: {role_data['name']}")
                    role = RoleSpec(user_id=user_id, **role_data)
                    session.add(role)
            
            session.commit()
