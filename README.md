# agent-registry-readiness-checker — Check Your AI Model/Tool/Agent Registry Is Fully Governed (Owner, Version, Kill Switch)

**AI gateways now unify model, MCP and agent management with a registry recording every model, tool and agent. Check a registry export for completeness of the approved assets themselves: an unregistered agent/tool in use, no owner, no version, permissions not separated per operation, no protocol declared (MCP/A2A), no last-reviewed date or a stale review, and no kill switch. 0–100 readiness score, GOVERNED / REVIEW / UNGOVERNED verdict.**

Tencent Cloud announced on 30 Dec 2026 an AI Gateway unifying model, MCP and agent management, with an AI Registry recording every model, tool and agent (aitoolmaps.com / PR Newswire Asia, 30 Dec 2026). A registry only governs what it fully records — this checker audits the completeness of the approved assets. It is distinct from a shadow-AI inventory of unapproved apps: this is registry completeness for assets you already approved.

## Features

- **Unregistered in use** — an agent/tool running without a registry entry (−25)
- **Owner and version** — no accountable owner (−15), no recorded version (−10)
- **Separated permissions** — one broad grant instead of per-operation permissions (−20)
- **Protocol declared** — no MCP/A2A protocol recorded for an agent/tool (−15)
- **Fresh review** — no last-reviewed date, or a review stale by more than 180 days (−15)
- **Kill switch** — no way to stop the asset from the registry (−20)
- **GOVERNED / REVIEW / UNGOVERNED verdict** with CI exit codes 0 / 1 / 2, so the check can gate a release
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only

## Quickstart

```bash
git clone https://github.com/armanahmed3/agent-registry-readiness-checker
cd agent-registry-readiness-checker

# Check the bundled fictional example
python3 agent_registry_readiness_checker.py fixtures/registry-export.json

# Machine-readable result for a pipeline
python3 agent_registry_readiness_checker.py fixtures/registry-export.json --json

# Run the tests (15 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/agent-registry-readiness-checker

## Example output

```text
Agent Registry Readiness Checker — UNGOVERNED (score 0/100) for Fictional company AI registry (3 asset(s))

- unregistered asset(s) in use: support-reply-agent
- no owner recorded for: support-reply-agent, invoice-lookup-tool
- no version recorded for: support-reply-agent, invoice-lookup-tool
- permissions not separated per operation (broad grant) for: support-reply-agent, invoice-lookup-tool
- no protocol declared (MCP/A2A) for: support-reply-agent, invoice-lookup-tool
- no last-reviewed date or review stale (>180 days) for: support-reply-agent, invoice-lookup-tool
- no kill switch for: support-reply-agent, invoice-lookup-tool

Recommendation: do not expand agent access until every asset in use is registered, owned and kill-switchable.
```

(The fixture is fictional. A registry where every asset is registered with owner, version, separated permissions, protocol, fresh review and kill switch scores 100 GOVERNED.)

## Input format

```json
{"registry": {"name": "Clean registry", "as_of": "2026-12-31", "assets": [
  {"name": "support-agent", "kind": "agent", "registered": true, "in_use": true,
   "owner": "ops", "version": "2.0.0", "permissions": ["tickets:read"],
   "permissions_separated": true, "protocol": "A2A",
   "last_reviewed": "2026-12-15", "kill_switch": true}]}
```

## Limitations (honest)

- It checks the registry export you describe. Whether an asset is truly in use, and whether its kill switch actually works, comes from your platform — this checker does not connect to your gateway.
- It audits registry completeness of approved assets, not unapproved shadow AI. Pair it with an inventory of connected apps and OAuth grants.
- Models are exempt from the protocol and kill-switch checks; agents and tools are not. Adjust the 180-day review window to your policy.

## Roadmap

- Configurable stale-review window and per-kind required fields
- Diff mode: registry changes between two exports
- Adapters for common AI gateway registry formats

## GitHub topics to set

`ai-agents` `agent-governance` `mcp` `a2a` `ai-gateway` `python` `ai-engineering` `audit` `ci`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
