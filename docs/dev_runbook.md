# Developer Runbook: Extending the Swarm

How to maintain and add features to Realms2Riches Swarm.

## 1. Adding New Agent Roles
1. Define the role in `backend/shared/roles/definitions.py` inside `DEFAULT_ROLES`.
2. Add a detailed `playbook` and `training_tags`.
3. Run `RepairTool.seed_data()` to add the new role to existing users.

## 2. Implementing New Tools
1. Create a new tool file in `backend/shared/tools/` (e.g., `my_new_tools.py`).
2. Use the `Tool` class and define Pydantic models for input/output.
3. Register the tools in `backend/shared/tools/registry.py` under `init_tools()`.
4. Ensure every tool has a unit test in `tests/backend/`.

## 3. RAG Pipeline Tuning
- Adjust `RAG_CHUNK_SIZE` and `RAG_CHUNK_OVERLAP` in `backend/shared/config/settings.py` to optimize for different document types.
- To add support for new file formats (e.g., Excel), update `backend/shared/rag/ingestion.py`.

## 4. Voice Engine Calibration
- Persona stability and similarity settings are found in the `persona` JSON field of `RoleSpec`.
- Use the `ElevenLabsVoiceEngine` to test new `voice_id` values.

## 5. Testing Patterns
- **Unit Tests**: Place in `tests/backend/` using pytest.
- **Mocking**: Use `unittest.mock` for all external APIs (Stripe, Groq, Gmail).
- **Integration**: Always run `python scripts/full_cycle_test.py` before pushing major core changes.
