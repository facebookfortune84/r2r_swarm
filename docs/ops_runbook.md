# Operations Runbook: Realms2Riches Swarm

This document outlines daily operational procedures for maintaining the Swarm platform.

## 1. System Monitoring
- **Primary Health Check**: Run `python scripts/healthcheck_backend.py` every hour.
- **Integration Status**: Access `/api/integrations/status` to verify Groq, Stripe, and ElevenLabs connectivity.
- **Worker Logs**: Monitor background task execution via `docker logs -f worker`.

## 2. Self-Healing & Repair
If any core dependency (DB, Redis, Chroma) fails:
1. Run the repair script: `python backend/shared/self_healing/repair.py`.
2. This will re-initialize schema, re-seed default roles, and verify connectivity.

## 3. License & Billing Ops
- **Stripe Webhooks**: Ensure the `STRIPE_WEBHOOK_SECRET` is valid. If checkout sessions fail to provision licenses, check the `webhooks` API logs for signature errors.
- **Manual Provisioning**: Use the `meta_tools` via an admin agent to manually adjust user limits if necessary.

## 4. Compliance Audits
- **Legal Review**: Once a month, or after major architectural changes, trigger a Legal Review Swarm via POST `/api/v1/legal/review`.
- **Suppressions**: Monitor the `/api/v1/outreach/unsubscribe` logs to ensure opt-outs are being processed.

## 5. Deployment Lifecycle
- **Version Bumping**: Use `python scripts/git_auto_version_and_push.py --bump=patch` for all production releases.
- **Zero-Downtime Updates**: Update `core_secondary` first, verify with `prelaunch_probe.py`, then switch traffic at the Nginx level before updating `core_primary`.
