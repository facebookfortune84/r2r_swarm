from sqlmodel import Session, select
from backend.shared.outreach.models import Sequence, SequenceStep
from backend.shared.outreach.defaults import DEFAULT_SEQUENCES
from backend.shared.db.session import engine
import logging

logger = logging.getLogger("content_seeder")

class ContentSeeder:
    @staticmethod
    def seed(user_id: int = 1):
        """Seeds default outreach sequences for a given user."""
        with Session(engine) as session:
            for seq_data in DEFAULT_SEQUENCES:
                # Check if sequence exists
                statement = select(Sequence).where(
                    Sequence.user_id == user_id,
                    Sequence.name == seq_data["name"]
                )
                existing = session.exec(statement).first()
                
                if not existing:
                    logger.info(f"Seeding outreach sequence: {seq_data['name']}")
                    seq = Sequence(
                        user_id=user_id,
                        name=seq_data["name"],
                        description=seq_data["description"]
                    )
                    session.add(seq)
                    session.commit()
                    session.refresh(seq)
                    
                    for step_data in seq_data["steps"]:
                        step = SequenceStep(
                            sequence_id=seq.id,
                            template_subject=step_data["subject"],
                            template_body=step_data["body"] + "<br><br>---<br><p style='font-size:10px; color:#666;'>You are receiving this email because we believe it is relevant to {{ company }}. <a href='{{ unsubscribe_link }}'>Unsubscribe</a></p>",
                            wait_days=step_data["wait_days"],
                            step_order=step_data["step_order"]
                        )
                        session.add(step)
            
            session.commit()
