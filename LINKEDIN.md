# LinkedIn post — agent-registry-readiness-checker (attach social-card.png)

Agent registries are becoming the control plane: Tencent Cloud announced on 30 Dec 2026 an AI Gateway unifying model, MCP and agent management, with an AI Registry recording every model, tool and agent (aitoolmaps.com / PR Newswire Asia, 30 Dec 2026).

But a registry only governs what it fully records. So I built the completeness check.

Built: agent-registry-readiness-checker — check an AI registry export (models, tools, agents) before you expand access.

What it checks:
• Unregistered agent/tool already in use
• No owner, no version recorded
• Permissions not separated per operation (one broad grant)
• No protocol declared (MCP/A2A)
• No last-reviewed date, or a stale review
• No kill switch
• 0–100 readiness score, GOVERNED / REVIEW / UNGOVERNED, CI exit codes

This is registry completeness for approved assets — different from hunting unapproved shadow AI. The bundled fictional registry — an unregistered agent in use, ownerless tools, broad permissions, stale reviews, no kill switch — scores 0/100 UNGOVERNED. A complete registry scores 100 GOVERNED.

15 tests passing, Python stdlib only, no API keys.

GitHub: https://github.com/armanahmed3/agent-registry-readiness-checker
Live demo: https://huggingface.co/spaces/flexfitfury9/agent-registry-readiness-checker

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. Rolling out agents across a team? Message me.

#AIAgents #AgentGovernance #MCP #AIGateway #BuildInPublic
