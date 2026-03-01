import pytest
from backend.shared.outreach.seeder import ContentSeeder
from backend.shared.outreach.models import Sequence, SequenceStep
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    return True

def test_content_seeding_logic():
    user_id = 999
    ContentSeeder.seed(user_id=user_id)
    
    with Session(engine) as session:
        # Check sequences
        sequences = session.exec(select(Sequence).where(Sequence.user_id == user_id)).all()
        assert len(sequences) == 3
        
        # Check steps for first sequence
        seq = sequences[0]
        steps = session.exec(select(SequenceStep).where(SequenceStep.sequence_id == seq.id)).all()
        assert len(steps) >= 1
        
        # Verify compliance footer is present
        assert "Unsubscribe" in steps[0].template_body
