#!/usr/bin/env python3
"""
Executive Account & AI GTM Deal Brief Copilot (Zero-Dependency Python 3.11+)

Synthesizes public account signals into a structured 1-Page C-Suite Deal Brief:
- Extracted strategic signals
- 3-scenario (Conservative / Base / Stretch) ROI model in AED & USD
- Persona-tailored commercial narrative
- Top 5 discovery questions
- Objection-handling matrix
- 30-60-90 day land-and-expand rollout plan

Works 100% offline with deterministic domain synthesis, and optionally enriches
the narrative using OPENAI_API_KEY or ANTHROPIC_API_KEY via Python stdlib urllib.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.request
from typing import Any

AED_PER_USD = 3.6725

PRESETS: dict[str, dict[str, Any]] = {
    "omnichannel_retail": {
        "account": "GCC Omnichannel Retail Group",
        "vertical": "retail_commerce",
        "persona": "VP Commercial",
        "motion": "retail_media",
        "deal_usd": 1_200_000,
        "signals": (
            "Scaling grocery and hypermarket e-commerce across UAE and KSA; "
            "launching high-margin retail media inventory across app and in-store screens; "
            "seeking incrementality measurement to unlock CPG joint business plans."
        ),
    },
    "aviation_hospitality": {
        "account": "MENA Flagship Aviation & Hospitality Group",
        "vertical": "aviation_hospitality",
        "persona": "Chief Digital Officer",
        "motion": "applied_ai_gtm",
        "deal_usd": 1_800_000,
        "signals": (
            "Investing in multilingual Arabic/English AI concierges for booking and disruption recovery; "
            "focused on lifting direct ancillary revenue and cutting contact-center handling time; "
            "strict UAE data residency and governance requirements."
        ),
    },
    "quick_commerce_marketplace": {
        "account": "Regional Quick-Commerce & Delivery Platform",
        "vertical": "logistics_qcommerce",
        "persona": "CMO",
        "motion": "creator_video_monetization",
        "deal_usd": 950_000,
        "signals": (
            "Defending category share ahead of Ramadan and summer travel peaks; "
            "expanding creator-led short-form video partnerships and merchant ad packages; "
            "pressure from board to prove incremental order lift over organic cannibalization."
        ),
    },
}

MOTION_PLAYBOOKS: dict[str, dict[str, Any]] = {
    "retail_media": {
        "label": "Retail Media & Commerce Monetization",
        "roi_mult": (2.2, 3.6, 5.1),
        "payback_months": (7, 4, 3),
        "headline": "Turn first-party shopper demand into high-margin, incrementality-verified media revenue.",
        "discovery": [
            "What share of your current vendor trade-marketing budget is still locked in offline end-caps vs. measurable digital retail media?",
            "How are CPG partners challenging you on incremental ROAS versus cannibalizing organic repeat orders?",
            "Where is the biggest operational bottleneck today: ad inventory yield, sales packaging, or self-serve advertiser adoption?",
            "Which top 20 supplier accounts could anchor a multi-quarter Joint Business Plan (JBP) over the next 6 months?",
            "What governance and first-party data clean-room standards must be met before scaling offsite audience extensions?",
        ],
        "objections": [
            ("Our CPG suppliers say onsite ads just tax organic demand.", "Run a 4-week geo/SKU holdout test on 2 hero categories to prove true incremental lift before expanding annual JBPs."),
            ("Our commercial team is stretched thin managing custom campaigns.", "Standardize 3 repeatable bronze/silver/gold packages and automate reporting briefs so account teams focus on C-suite renewals."),
            ("We need margin fast, not a 12-month platform rebuild.", "Start with a 60-day commercial pilot on existing top-traffic surfaces; fund phase-2 tech from pilot ad margin."),
        ],
    },
    "applied_ai_gtm": {
        "label": "Applied AI & Agentic Workflow Transformation",
        "roi_mult": (2.5, 4.2, 6.4),
        "payback_months": (6, 4, 2),
        "headline": "Move from isolated AI pilots to governed, revenue-linked production workflows in 90 days.",
        "discovery": [
            "Which 2 high-volume customer or commercial workflows carry the highest manual cost or conversion drop-off today?",
            "What prevented earlier GenAI proofs-of-concept from graduating into production SLA ownership?",
            "How strict are your regional data-residency, Arabic/English dialect accuracy, and human-in-the-loop QA bars?",
            "Who owns the P&L benefit when handling time drops or conversion lifts: Digital, Ops, or Commercial?",
            "What proof points does your executive committee need at Day 60 to greenlight full multi-market rollout?",
        ],
        "objections": [
            ("We've seen too many AI demos fail in production.", "Anchor on one bounded workflow with an automated QA rubric and human-in-the-loop escalation before touching broader processes."),
            ("Data residency and brand-safety risk are non-negotiable.", "Deploy with regional inference residency, zero training retention, and auditable quality gates from Day 1."),
            ("Change management across frontline teams is slow.", "Co-design the workflow with 10 frontline champions during Weeks 1-3 so adoption pulls from the team rather than top-down mandates."),
        ],
    },
    "creator_video_monetization": {
        "label": "Video, Creator & Full-Funnel Ads Growth",
        "roi_mult": (2.0, 3.3, 4.8),
        "payback_months": (6, 4, 3),
        "headline": "Bridge creator storytelling and performance measurement to capture net-new demand at scale.",
        "discovery": [
            "How are you currently connecting upper-funnel video and creator spend to downstream app installs or store revenue?",
            "Where does creator campaign execution break down most: creator discovery, approval velocity, or paid amplification?",
            "How early do your teams lock peak-season (Ramadan / Q4) creative and inventory commitments?",
            "What proportion of current media spend is hitting diminishing returns in bottom-funnel search?",
            "If we proved incremental new-customer acquisition on a 6-week sprint, what budget tier opens up next quarter?",
        ],
        "objections": [
            ("Video and creator campaigns look weaker on last-click ROAS.", "Pair last-click dashboards with incremental reach and new-to-brand lift metrics so finance sees net-new customer value."),
            ("Creator workflows take too much manual coordination.", "Use pre-vetted creator tiers and modular brief templates to cut launch lead time by 25-40%."),
            ("Peak-season CPM inflation eats into unit economics.", "Lock hybrid creator + always-on performance inventory 6 weeks ahead of peak to smooth effective CPM."),
        ],
    },
    "cloud_data_platform": {
        "label": "Cloud, Data & Commercial Analytics Modernization",
        "roi_mult": (2.1, 3.5, 5.2),
        "payback_months": (8, 5, 3),
        "headline": "Unify fragmented customer and revenue data into real-time commercial decision infrastructure.",
        "discovery": [
            "How many days does it currently take commercial leadership to get a unified cross-channel revenue and margin view?",
            "Which legacy data silos block real-time personalization or automated demand forecasting?",
            "How are you balancing sovereign/regional cloud compliance with speed of AI model deployment?",
            "What annual infrastructure or licensing spend could be consolidated by modernizing the analytics layer?",
            "Which commercial use case can self-fund the broader data migration within 2 quarters?",
        ],
        "objections": [
            ("Data migrations drag on for years without business payoff.", "Tie Phase 1 strictly to 1 commercial use case (e.g., churn or pricing intelligence) that pays back inside 90 days."),
            ("Our internal engineering bandwidth is fully booked.", "Use a lightweight forward-deployed sprint model to ship the reference pipeline and hand over clean docs + runbooks."),
            ("Cloud consumption costs can spiral unpredictably.", "Build FinOps unit-cost telemetry and hard budget guardrails directly into the initial deployment."),
        ],
    },
}

PERSONA_ANGLES: dict[str, str] = {
    "CMO": "Frame around incremental customer acquisition, brand-to-performance attribution, and defending marketing budget in CFO reviews.",
    "Chief Digital Officer": "Frame around time-to-production, architectural governance, measurable digital conversion lift, and avoiding pilot purgatory.",
    "VP Commercial": "Frame around net-new revenue velocity, JBP expansion with flagship accounts, seller productivity, and margin protection.",
    "CIO": "Frame around regional data residency, security/QA guardrails, clean integration with existing stack, and predictable FinOps unit economics.",
}


def extract_signal_themes(signals: str) -> list[str]:
    parts = [p.strip(" .;\n\t-") for p in re.split(r"[;\n\.]+", signals or "") if p.strip()]
    if not parts:
        return ["Driving profitable regional growth while modernizing commercial operations."]
    return parts[:4]


def build_brief(
    account: str,
    vertical: str,
    persona: str,
    motion: str,
    deal_usd: float,
    signals: str,
) -> dict[str, Any]:
    pb = MOTION_PLAYBOOKS.get(motion, MOTION_PLAYBOOKS["applied_ai_gtm"])
    c_m, b_m, s_m = pb["roi_mult"]
    c_p, b_p, s_p = pb["payback_months"]
    themes = extract_signal_themes(signals)

    scenarios = [
        {
            "case": "Conservative",
            "roi_multiple": c_m,
            "impact_usd": round(deal_usd * c_m, 0),
            "impact_aed": round(deal_usd * c_m * AED_PER_USD, 0),
            "payback_months": c_p,
        },
        {
            "case": "Base Case",
            "roi_multiple": b_m,
            "impact_usd": round(deal_usd * b_m, 0),
            "impact_aed": round(deal_usd * b_m * AED_PER_USD, 0),
            "payback_months": b_p,
        },
        {
            "case": "Stretch",
            "roi_multiple": s_m,
            "impact_usd": round(deal_usd * s_m, 0),
            "impact_aed": round(deal_usd * s_m * AED_PER_USD, 0),
            "payback_months": s_p,
        },
    ]

    rollout = [
        {"phase": "Days 1-30 (Align & Scope)", "goal": f"Lock executive sponsor ({persona}), baseline KPIs, data/governance sign-off, and select 1 high-visibility pilot scope."},
        {"phase": "Days 31-60 (Prove Value)", "goal": "Ship live pilot with automated QA and incrementality tracking; run mid-sprint checkpoint with commercial + finance leads."},
        {"phase": "Days 61-90 (Scale & JBP)", "goal": "Publish verified ROI readout, codify team playbooks, and convert pilot into annual multi-market expansion agreement."},
    ]

    return {
        "account": account.strip(),
        "vertical": vertical,
        "persona": persona,
        "motion": motion,
        "motion_label": pb["label"],
        "deal_usd": round(deal_usd, 0),
        "deal_aed": round(deal_usd * AED_PER_USD, 0),
        "headline": pb["headline"],
        "persona_angle": PERSONA_ANGLES.get(persona, PERSONA_ANGLES["VP Commercial"]),
        "signal_themes": themes,
        "scenarios": scenarios,
        "discovery_questions": pb["discovery"],
        "objections": [{"objection": o, "response": r} for o, r in pb["objections"]],
        "rollout": rollout,
        "llm_note": None,
    }


def optional_llm_enrichment(brief: dict[str, Any]) -> str | None:
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not openai_key:
        return None
    prompt = (
        f"Write a crisp 3-sentence C-suite executive opener for {brief['persona']} at {brief['account']} "
        f"focused on {brief['motion_label']}. Public signals: {'; '.join(brief['signal_themes'])}. "
        f"Base-case Year-1 value is USD {brief['scenarios'][1]['impact_usd']:,.0f}. No buzzwords."
    )
    payload = json.dumps({
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def render_markdown(brief: dict[str, Any]) -> str:
    lines = [
        f"# Executive Deal Brief: {brief['account']}",
        "",
        f"- **Target Buyer:** {brief['persona']} | **Motion:** {brief['motion_label']}",
        f"- **Target Investment:** USD {brief['deal_usd']:,.0f} (AED {brief['deal_aed']:,.0f})",
        f"- **Core Thesis:** {brief['headline']}",
        f"- **Executive Angle ({brief['persona']}):** {brief['persona_angle']}",
        "",
    ]
    if brief.get("llm_note"):
        lines.extend(["## Executive Opener (LLM-Synthesized)", brief["llm_note"], ""])

    lines.append("## 1. Public Signals & Strategic Priorities")
    for t in brief["signal_themes"]:
        lines.append(f"- {t}")

    lines.extend([
        "",
        "## 2. Quantified Value Hypothesis (Year-1)",
        "| Scenario | ROI Multiple | Est. Impact (USD) | Est. Impact (AED) | Payback |",
        "|---|---:|---:|---:|---:|",
    ])
    for s in brief["scenarios"]:
        lines.append(
            f"| {s['case']} | {s['roi_multiple']:.1f}x | USD {s['impact_usd']:,.0f} | "
            f"AED {s['impact_aed']:,.0f} | {s['payback_months']} mo |"
        )

    lines.extend(["", "## 3. Top 5 C-Suite Discovery Questions"])
    for idx, q in enumerate(brief["discovery_questions"], 1):
        lines.append(f"{idx}. {q}")

    lines.extend([
        "",
        "## 4. Objection-Handling Matrix",
        "| Likely Pushback | Commercial Response |",
        "|---|---|",
    ])
    for item in brief["objections"]:
        lines.append(f"| {item['objection']} | {item['response']} |")

    lines.extend(["", "## 5. 30-60-90 Day Land-and-Expand Plan"])
    for r in brief["rollout"]:
        lines.append(f"- **{r['phase']}:** {r['goal']}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Executive Account & AI GTM Deal Brief Copilot")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default="omnichannel_retail")
    parser.add_argument("--account", default=None)
    parser.add_argument("--vertical", default=None)
    parser.add_argument("--persona", choices=sorted(PERSONA_ANGLES.keys()), default=None)
    parser.add_argument("--motion", choices=sorted(MOTION_PLAYBOOKS.keys()), default=None)
    parser.add_argument("--deal-usd", type=float, default=None)
    parser.add_argument("--signals", default=None)
    parser.add_argument("--llm", action="store_true", help="Optionally enrich opener via OPENAI_API_KEY")
    parser.add_argument("--markdown", action="store_true", help="Render 1-page markdown brief")
    args = parser.parse_args()

    p = PRESETS[args.preset]
    brief = build_brief(
        account=args.account or p["account"],
        vertical=args.vertical or p["vertical"],
        persona=args.persona or p["persona"],
        motion=args.motion or p["motion"],
        deal_usd=args.deal_usd if args.deal_usd is not None else p["deal_usd"],
        signals=args.signals if args.signals is not None else p["signals"],
    )
    if args.llm:
        brief["llm_note"] = optional_llm_enrichment(brief)

    if args.markdown:
        print(render_markdown(brief))
    else:
        print(json.dumps(brief, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
