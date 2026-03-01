# Realms2Riches Swarm: Content Strategy & Assets

This document contains high-quality outreach sequences and blog content templates for the Swarm platform.

## 1. Outreach Sequences (Seeded in DB)

### Sequence A: Solo Founder "The Bottleneck Breaker"
- **Focus**: Time reclamation and high-level leverage.
- **Tone**: Entrepreneurial, empathetic, direct.

### Sequence B: Agency "Scale Without Overhead"
- **Focus**: Increasing client capacity and digital back-office execution.
- **Tone**: Operational, professional, growth-oriented.

### Sequence C: SaaS "Infrastructure Intelligence"
- **Focus**: Compliance, devops, and architectural audits.
- **Tone**: Technical, rigorous, safety-first.

---

## 2. Blog & Content Templates

The following outlines are designed to be filled by the **Swarm Marketing Agents** or human editors.

### Post 1: The Rise of the Virtual Software Company
- **Title**: Why Your Next Hire Should Be a Swarm, Not a Freelancer.
- **Outline**:
    - The high cost of human management (meetings, payroll, churn).
    - Introduction to "Agentic Swarms": Specialized roles working in parallel.
    - How the virtual office concept works with Realms2Riches.
    - Conclusion: Scale your vision, not your overhead.

### Post 2: Voice-First AI: Why We Built Barge-In Meetings
- **Title**: Stop Chatting, Start Talking: The Future of Real-Time AI Collaboration.
- **Outline**:
    - The limitations of text-only AI (latency, lack of nuance).
    - The technology behind ElevenLabs + Groq integration.
    - Use case: Redirecting an agent's goal mid-sentence during a "Sprint Planning" call.
    - Conclusion: Natural collaboration is the new standard.

### Post 3: Compliance by Design in the Age of AI
- **Title**: How Our Compliance Agents Generate Their Own ToS.
- **Outline**:
    - The hidden legal risks of autonomous AI.
    - Why static legal templates don't work for dynamic codebases.
    - The "Repo Scan -> Draft -> Review" pipeline.
    - Conclusion: Safe innovation requires autonomous compliance.

---

## 3. How to Customize Assets

### Email Templates
Modify `backend/shared/outreach/defaults.py` to change the core template copy. These will be re-seeded if the `repair.py` script is run and the sequence names don't match.

### Blog Posts
Insert new rows into the `BlogPost` table using the `/api/v1/blog/posts` (if implemented for POST) or directly via SQL for the initial launch. The frontend renders Markdown from the `content` field.
