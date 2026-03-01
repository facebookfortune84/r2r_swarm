import pytest
from scripts.git_auto_version_and_push import bump_version
from backend.shared.self_healing.repair import RepairTool
from unittest.mock import patch, MagicMock

def test_version_bump_logic():
    assert bump_version("0.1.0", "patch") == "0.1.1"
    assert bump_version("0.1.0", "minor") == "0.2.0"
    assert bump_version("0.1.9", "patch") == "0.1.10"
    assert bump_version("1.0.0", "major") == "2.0.0"
    # Invalid version fallback
    assert bump_version("invalid", "patch") == "0.1.1"

@pytest.mark.asyncio
async def test_repair_dependency_check():
    # Mock redis and sqlmodel
    with patch("backend.shared.self_healing.repair.Session") as mock_session, 
         patch("redis.from_url") as mock_redis:
        
        # Setup mocks for success
        mock_redis.return_value.ping.return_value = True
        
        result = RepairTool.check_dependencies()
        assert result is True
        
        # Setup mocks for failure
        mock_redis.return_value.ping.side_effect = Exception("error")
        result_fail = RepairTool.check_dependencies()
        assert result_fail is False
