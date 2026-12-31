#!/usr/bin/env python3
"""Agent Registry Readiness Checker — is every approved asset governed?

AI gateways now unify model, MCP and agent management with a registry
recording every model, tool and agent. Check a registry export for
completeness of the approved assets themselves: an unregistered agent/tool
in use, no owner, no version, permissions not separated per operation, no
protocol declared (MCP/A2A), no last-reviewed date or a stale review, and
no kill switch. (Distinct from a shadow-AI inventory of unapproved apps:
this audits whether approved assets are fully registered and governed.)

Verdicts: GOVERNED / REVIEW / UNGOVERNED. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network.
"""
from __future__ import annotations
import argparse, datetime, json, sys

STALE_DAYS = 180

def _parse_date(value):
    try:
        return datetime.date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None

def check_registry(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    reg = payload.get("registry") or {}
    if not isinstance(reg, dict): reg = {}
    assets = reg.get("assets") or []
    if not isinstance(assets, list): assets = []
    assets = [a for a in assets if isinstance(a, dict)]
    as_of = _parse_date(reg.get("as_of")) or datetime.date.today()
    findings, notes = [], []
    score = 100
    def names(pred):
        return [str(a.get("name") or "(unnamed)") for a in assets if pred(a)]
    if not assets:
        score = 0
        findings.append("registry export contains no assets — nothing is registered or governed")
    unregistered = names(lambda a: a.get("in_use") and a.get("registered") is not True)
    if unregistered:
        score -= 25
        findings.append("unregistered asset(s) in use: " + ", ".join(unregistered))
    no_owner = names(lambda a: not str(a.get("owner") or "").strip())
    if no_owner:
        score -= 15
        findings.append("no owner recorded for: " + ", ".join(no_owner))
    no_version = names(lambda a: not str(a.get("version") or "").strip())
    if no_version:
        score -= 10
        findings.append("no version recorded for: " + ", ".join(no_version))
    def broad_permissions(a):
        if a.get("permissions_separated") is False:
            return True
        perms = a.get("permissions") or []
        if isinstance(perms, list):
            return any(str(p).strip() in ("*", "all", "admin", "full_access") for p in perms)
        return False
    broad = names(broad_permissions)
    if broad:
        score -= 20
        findings.append("permissions not separated per operation (broad grant) for: " + ", ".join(broad))
    def no_protocol(a):
        kind = str(a.get("kind") or "").lower()
        if kind == "model":
            return False
        return str(a.get("protocol") or "").strip().upper() not in ("MCP", "A2A")
    protocol = names(no_protocol)
    if protocol:
        score -= 15
        findings.append("no protocol declared (MCP/A2A) for: " + ", ".join(protocol))
    def stale_review(a):
        reviewed = _parse_date(a.get("last_reviewed"))
        return reviewed is None or (as_of - reviewed).days > STALE_DAYS
    stale = names(stale_review)
    if assets and stale:
        score -= 15
        findings.append(f"no last-reviewed date or review stale (>{STALE_DAYS} days) for: " + ", ".join(stale))
    def no_kill_switch(a):
        kind = str(a.get("kind") or "").lower()
        if kind == "model":
            return False
        return a.get("kill_switch") is not True and a.get("disable_switch") is not True
    kill = names(no_kill_switch)
    if kill:
        score -= 20
        findings.append("no kill switch for: " + ", ".join(kill))
    if assets and not findings:
        notes.append(f"all {len(assets)} asset(s) registered with owner, version, separated permissions, protocol, fresh review and kill switch")
    score = max(0, min(100, score))
    verdict = "GOVERNED" if score >= 85 else "REVIEW" if score >= 50 else "UNGOVERNED"
    return {"registry": str(reg.get("name") or "(unnamed registry)"),
            "assets": len(assets), "score": score, "verdict": verdict,
            "findings": findings, "notes": notes,
            "unregistered_in_use": unregistered, "no_owner": no_owner,
            "no_version": no_version, "broad_permissions": broad,
            "no_protocol": protocol, "stale_review": stale if assets else [],
            "no_kill_switch": kill}

def render_report(r: dict) -> str:
    lines = [f"Agent Registry Readiness Checker — {r['verdict']} (score {r['score']}/100) for {r['registry']} ({r['assets']} asset(s))", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No registry problems found."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"GOVERNED": "Recommendation: every approved asset is registered and governed — keep reviews fresh.",
                   "REVIEW": "Recommendation: complete the missing registry fields, then re-check before the next release.",
                   "UNGOVERNED": "Recommendation: do not expand agent access until every asset in use is registered, owned and kill-switchable."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("registry", help="JSON file: registry")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.registry, encoding="utf-8") as fh:
        r = check_registry(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"GOVERNED": 0, "REVIEW": 1, "UNGOVERNED": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
