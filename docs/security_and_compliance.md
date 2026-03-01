# Security & Compliance Standards

Realms2Riches Swarm is built with a "Safety-First" architecture.

## 1. Data Isolation (Multi-Tenancy)
- **RAG Security**: Every user has a unique collection in ChromaDB. One user's data is mathematically inaccessible to another.
- **Role Scoping**: RAG queries are scoped by `user_id` and `role_tag` to ensure context relevance and privacy.

## 2. Credential Protection
- **Encryption**: All external integration tokens (Gmail, LinkedIn) are encrypted at rest using `cryptography.fernet` with a rotating `ENCRYPTION_KEY`.
- **Environment Hygiene**: Secrets are never logged, committed to git, or returned in API responses.

## 3. LLM Safety & Hallucination Mitigation
- **Strict Context**: All RAG-driven prompts include explicit "Answer ONLY from context" instructions.
- **Multi-Agent Review**: Critical business actions (payments, high-volume email) require approval from a senior "Validator" role (Director/VP level).

## 4. Legal Compliance
- **Outreach**: Every email sent via the Gmail API includes an automated legal footer with Unsubscribe links and links to our ToS/Privacy Policy.
- **Autonomous Legal Review**: Our Legal Swarm scans the codebase to generate accurate, up-to-date policies based on actual data processing activities.

## 5. Human-in-the-Loop
- **Voice Barge-In**: Users can interrupt any voice meeting to take manual control.
- **Task Verification**: All long-running missions result in a "Meeting Log" or "Draft" that must be accepted before final execution.
