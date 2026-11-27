# Executive Account & AI GTM Deal Brief Copilot

A lightweight commercial intelligence engine that turns raw public company signals (earnings call highlights, market expansion news, product launches) into a structured **1-Page C-Suite Deal Brief** in seconds.

Designed for **AI Go-To-Market, Strategic Partnerships, and Enterprise Monetization teams** preparing for CMO, CDO, VP Commercial, or CIO meetings across MENA and global markets.

---

## 1-Click Live Web App (GitHub Pages)
* Deploy directly via **Settings -> Pages -> Deploy from branch (`main` / `/root`)**.
* Open `index.html` in any browser — zero build step, zero third-party packages, zero API keys required for instant interactive mode.

## What It Generates
1. **Executive Situation & Public Signal Extraction:** Distills raw public announcements into commercial priorities.
2. **Quantified Value Hypothesis (AED & USD):** Conservative / Base / Stretch Year-1 impact model with payback period.
3. **Persona-Tailored Pitch Narrative:** Adapts language for **CMO**, **Chief Digital Officer**, **VP Commercial**, or **CIO**.
4. **Top 5 C-Suite Discovery Questions:** High-signal questions tuned to the selected motion (Applied AI GTM, Retail Media, Video/Creator Monetization, or Cloud/Data).
5. **Objection-Handling Matrix:** Sharp, non-fluff responses to the 3 most common regional enterprise pushbacks.
6. **30-60-90 Day Land-and-Expand Plan:** Concrete pilot-to-scale execution roadmap.

## Python CLI Usage (Zero Dependencies, Python 3.11+)

```bash
# Generate a markdown executive deal brief from a built-in MENA preset
python3 brief_engine.py --preset omnichannel_retail --markdown

# Generate a custom brief from your own public notes
python3 brief_engine.py \
  --account "Regional Quick-Commerce Group" \
  --vertical logistics_qcommerce \
  --persona "VP Commercial" \
  --motion retail_media \
  --deal-usd 1500000 \
  --signals "Expanding grocery dark stores across UAE and KSA; targeting profitable unit economics and high-margin ad revenue." \
  --markdown

# Optional: enrich narrative with a live LLM (uses stdlib urllib, no SDK required)
OPENAI_API_KEY="sk-..." python3 brief_engine.py --preset aviation_hospitality --llm --markdown

# Run unit tests
python3 -m unittest discover -s tests -v
```

## Repo Structure
```text
exec-deal-brief-copilot/
├── index.html                # Interactive 1-page brief builder (GitHub Pages ready)
├── brief_engine.py           # Zero-dependency Python synthesis + optional LLM CLI
├── tests/
│   └── test_brief_engine.py  # Automated unit tests
└── README.md
```

*All sample presets use illustrative synthetic company scenarios and public industry mechanics — zero proprietary or client PII.*
