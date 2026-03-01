import pytest
from backend.shared.swarm.engine import SovereignSwarm
from backend.shared.outreach.gmail_client import GmailClient
from backend.shared.tools.affiliate_tools import affiliate_scraper
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from unittest.mock import patch, MagicMock

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    return True

@pytest.mark.asyncio
async def test_sovereign_swarm_initialization():
    # Verify that SovereignSwarm can be initialized (tests imports)
    swarm = SovereignSwarm(user_id=1)
    assert swarm.llm is not None

@pytest.mark.asyncio
async def test_gmail_client_structure():
    # Verify GmailClient can be initialized (tests imports)
    client = GmailClient(user_id=1)
    assert client.stt_model == "distil-whisper-large-v3-en"

@pytest.mark.asyncio
async def test_affiliate_scraper_execution():
    # Verify affiliate_scraper can run (tests imports and models)
    with patch("backend.shared.tools.affiliate_tools.affiliate_discovery") as mock_disc:
        mock_disc.return_value = {"links": [{"url": "http://test.com/aff", "label": "Test", "source_page": "http://source.com"}]}
        
        result = await affiliate_scraper("http://source.com")
        assert result["new_links_count"] == 1

@pytest.mark.asyncio
async def test_swarm_execute_task_logic():
    from backend.shared.swarm.models import Task
    swarm = SovereignSwarm(user_id=1)
    task = Task(user_id=1, goal="test", description="test", requested_roles=[])
    
    with patch("backend.shared.swarm.engine.Session") as mock_session:
        # Mock role lookup to avoid DB
        mock_session.return_value.__enter__.return_value.exec.return_value.first.return_value = None
        await swarm.execute_task(task)
        assert task.error == "No agent found for task."
