from typing import List, Dict, Any

DEFAULT_SEQUENCES: List[Dict[str, Any]] = [
    {
        "name": "Solo Founder: The Bottleneck Breaker",
        "description": "Sequence for solopreneurs wearing too many hats, focused on time reclamation.",
        "steps": [
            {
                "subject": "Stop being the bottleneck at {{ company }}",
                "body": """Hi {{ name }},<br><br>
                I've been following {{ company }} and love the mission. But as a founder, I know you're likely wearing 10 hats at once.<br><br>
                What if you could delegate lead discovery, tech spec drafting, and market research to an autonomous workforce that never sleeps?<br><br>
                We built **Realms2Riches Swarm** to give solo founders the leverage of a 10-person team without the payroll overhead.<br><br>
                Would you be open to a 5-minute brainstorm on how a virtual swarm could reclaim your time?<br><br>
                Best,<br>
                {{ sender_name }}<br>
                Realms2Riches Swarm Team""",
                "wait_days": 0,
                "step_order": 0
            },
            {
                "subject": "How to scale {{ company }} without hiring",
                "body": """Hi {{ name }},<br><br>
                Following up on my last note. Most founders find that 60% of their day is spent on "grunt work" that doesn't move the needle.<br><br>
                Our specialized **SDR and Engineering agents** handle that grunt work for you. You can even join live voice meetings with them to redirect their goals in real-time.<br><br>
                Is this something {{ company }} would benefit from this quarter?<br><br>
                Best,<br>
                {{ sender_name }}""",
                "wait_days": 3,
                "step_order": 1
            }
        ]
    },
    {
        "name": "Agency: Scale Without Overhead",
        "description": "For small agencies looking to increase client capacity using AI swarms.",
        "steps": [
            {
                "subject": "More clients, less stress for {{ company }}",
                "body": """Hi {{ name }},<br><br>
                Managing client deliverables at {{ company }} usually means managing a revolving door of freelancers.<br><br>
                Our multi-agent swarms can handle the heavy lifting of repo scans, technical spec generation, and outreach campaigns—leaving your core team to focus on high-level strategy.<br><br>
                Would you like to see how our **Agency Swarm** can act as your digital back-office?<br><br>
                Cheers,<br>
                {{ sender_name }}""",
                "wait_days": 0,
                "step_order": 0
            },
            {
                "subject": "Your new AI workforce is ready",
                "body": """Hi {{ name }}, quick follow up.<br><br>
                Imagine having a **Compliance Officer** and a **Senior Engineer** working 24/7 to ensure your client's projects are architecturally sound and audit-ready.<br><br>
                That's exactly what the Realms2Riches Swarm provides. No overhead, 100% execution.<br><br>
                Worth a quick look? [Link to Marketplace]<br><br>
                Best,<br>
                {{ sender_name }}""",
                "wait_days": 4,
                "step_order": 1
            }
        ]
    },
    {
        "name": "SaaS: Infrastructure Intelligence",
        "description": "For small SaaS teams needing devops and compliance support.",
        "steps": [
            {
                "subject": "Audit-ready infrastructure for {{ company }}",
                "body": """Hi {{ name }},<br><br>
                Building SaaS is hard. Keeping it compliant and scalable is harder.<br><br>
                Our **Compliance and DevOps agents** can scan your repository, identify bottlenecks, and generate your ToS/Privacy policies automatically based on your actual code.<br><br>
                Could {{ company }} use an extra set of expert AI hands on the infrastructure side?<br><br>
                Best,<br>
                {{ sender_name }}""",
                "wait_days": 0,
                "step_order": 0
            }
        ]
    }
]
