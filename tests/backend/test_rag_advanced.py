import pytest
from backend.shared.rag.chroma_client import rag_client
from backend.shared.rag.ingestion import ingest_file, ingest_url
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
import asyncio

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user1 = session.exec(select(User).where(User.email == "user1@example.com")).first()
        if not user1:
            user1 = User(email="user1@example.com", password_hash="dummy")
            session.add(user1)
        
        user2 = session.exec(select(User).where(User.email == "user2@example.com")).first()
        if not user2:
            user2 = User(email="user2@example.com", password_hash="dummy")
            session.add(user2)
            
        session.commit()
        session.refresh(user1)
        session.refresh(user2)
    return user1.id, user2.id

@pytest.mark.asyncio
async def test_file_ingestion_and_query(setup_db):
    user1_id, user2_id = setup_db
    
    # Ingest for user 1
    content = b"The secret password for user 1 is 'GOLDEN_FLEECE'."
    ids = await ingest_file(user1_id, content, "secret.txt", {"role": "Engineer"})
    assert len(ids) > 0
    
    # Query as user 1
    results = rag_client.query(user1_id, "What is the secret password?", n_results=1)
    assert "GOLDEN_FLEECE" in results["documents"][0][0]
    
    # Query as user 2 (should be empty collection or not find user 1's data)
    # user 2 has their own collection in RAGClient.get_collection
    results2 = rag_client.query(user2_id, "What is the secret password?", n_results=1)
    if results2["documents"]:
        assert "GOLDEN_FLEECE" not in results2["documents"][0]

@pytest.mark.asyncio
async def test_role_scoped_query(setup_db):
    user1_id, _ = setup_db
    
    # Ingest doc for Engineer role
    await ingest_file(user1_id, b"Engineering specs for the bridge.", "specs.txt", {"role": "Engineer"})
    # Ingest doc for Marketer role
    await ingest_file(user1_id, b"Marketing plan for the launch.", "plan.txt", {"role": "Marketer"})
    
    # Query scoped to Engineer
    results = rag_client.query(user1_id, "bridge", where={"role": "Engineer"})
    assert len(results["documents"][0]) > 0
    assert "Engineering" in results["documents"][0][0]
    
    # Query scoped to Marketer
    results_m = rag_client.query(user1_id, "bridge", where={"role": "Marketer"})
    assert len(results_m["documents"][0]) == 0 or "Engineering" not in results_m["documents"][0][0]
