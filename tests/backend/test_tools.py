import pytest
from backend.shared.tools.code_tools import repo_file_reader
from backend.shared.tools.marketing_tools import lead_scoring
import os

@pytest.mark.asyncio
async def test_repo_file_reader():
    # Test reading a file
    with open("test_file.txt", "w") as f:
        f.write("hello world")
    
    result = await repo_file_reader("test_file.txt")
    assert result["content"] == "hello world"
    os.remove("test_file.txt")

@pytest.mark.asyncio
async def test_repo_file_reader_not_found():
    result = await repo_file_reader("non_existent_file.txt")
    assert "error" in result

@pytest.mark.asyncio
async def test_lead_scoring():
    lead_data = {
        "email": "test@example.com",
        "company": "Test Co",
        "role": "Founder"
    }
    result = await lead_scoring(lead_data)
    assert result["score"] >= 60 # 20 (email) + 10 (company) + 30 (role)
    assert "High value role" in result["reasons"]
