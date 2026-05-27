# Fetching index data (NSE + Sensex)
# For NSE indices, you can either:
# Use yfinance (simpler, but ticker mapping needed), or
# Hit NSE’s JSON endpoints (more brittle, but direct)
# Here’s a yfinance-based approach that’s robust enough for daily use:
    
import yfinance as yf
import pandas as pd
from datetime import datetime

NSE_INDEX_TICKERS = {
    "NIFTY_50": "^NSEI",
    "NIFTY_BANK": "^NSEBANK",
   
    
}

#"NIFTY_NEXT_50": "^NSMIDCP",   
# # adjust if needed#"NIFTY_MIDCAP_100": "^NSEMDCP100",  # verify mapping
#"NIFTY_SMALLCAP_100": "^NSESMCP100",  # verify mapping
#"NIFTY_FIN_SERV": "^NSEFIN",   # verify mapping

BSE_INDEX_TICKERS = {
    "SENSEX": "^BSESN",
}

def fetch_index_snapshot(tickers: dict, as_of: datetime = None) -> dict:
    if as_of is None:
        as_of = datetime.today()
    date_str = as_of.strftime("%Y-%m-%d")

    snapshot = {}
    for name, ticker in tickers.items():
        data = yf.download(ticker, period="5d", interval="1d", progress=False)
        if data.empty:
            continue
        latest = data.iloc[-1]
        prev = data.iloc[-2] if len(data) > 1 else None

        close = float(latest["Close"].iloc[0])

        open_ = float(latest["Open"].iloc[0])

        high = float(latest["High"].iloc[0])

        low = float(latest["Low"].iloc[0])


        if prev is not None:
            prev_close = float(prev["Close"].iloc[0])
            pct_chg = (close - prev_close) / prev_close * 100
        else:
            pct_chg = 0.0

        snapshot[name] = {
            "date": date_str,
            "open": round(open_, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(close, 2),
            "pct_chg": round(pct_chg, 2),
        }

    return snapshot

def get_all_indices_snapshot():
    nse = fetch_index_snapshot(NSE_INDEX_TICKERS)
    bse = fetch_index_snapshot(BSE_INDEX_TICKERS)
    return {**nse, **bse}

"""
#
#You’ll want to verify ticker mappings for some of the non-standard indices once, then you’re set.
#Fetching FII/DII flows (CSV-style)
#If you have a CSV downloaded daily (or a URL that returns CSV), you can do:

import pandas as pd
from pathlib import Path

def load_flows_from_csv(path: str) -> dict:
    df = pd.read_csv(path)
    # Expecting columns like: Date, FII, DII
    df["Date"] = pd.to_datetime(df["Date"])
    latest = df.sort_values("Date").iloc[-1]

    return {
        "date": latest["Date"].strftime("%Y-%m-%d"),
        "fii_net": float(latest["FII"]),
        "dii_net": float(latest["DII"]),
    }


#If you later wire this to an NSE/BSE or AMFI-like endpoint, you just swap the loader.
#5. Building the data model for the template
#You want a single object that the template can consume:

from datetime import datetime

def build_market_snapshot(
    index_data: dict,
    flows_data: dict | None = None,
) -> dict:
    today = datetime.today().strftime("%d %B %Y")

    snapshot = {
        "date": today,
        "indices": index_data,
        "flows": flows_data or {},
        # You can add more keys later: breadth, vix, sectors, etc.
    }
    return snapshot

#6. Jinja2 Markdown template
#Save this as templates/daily_note.md.j2 and tweak as you like:

# India Market Daily Note — {{ date }}

*Prepared by: {{ analyst_name }} — {{ desk_name }}*

#---

## 1. Market summary

**Headline view:**  
{{ headline_view }}

**Index performance:**

| Index                | Open   | High   | Low    | Close  | % Chg |
|----------------------|--------|--------|--------|--------|------:|
{% for key, idx in indices.items() -%}
| {{ key }} | {{ idx.open }} | {{ idx.high }} | {{ idx.low }} | {{ idx.close }} | {{ idx.pct_chg }} |
{% endfor %}

---

## 2. Intraday price action

### Nifty 50
{{ nifty_intraday }}

### Bank Nifty
{{ banknifty_intraday }}

### Sensex
{{ sensex_intraday }}

---

## 3. Flows & breadth

**FII/DII flows (₹ crore):**

- FII net: {{ flows.fii_net if flows else "N/A" }}
- DII net: {{ flows.dii_net if flows else "N/A" }}

**Breadth / other notes:**  
{{ breadth_notes }}



## 4. Key triggers & macro drivers

{{ triggers_section }}



## 5. Technical levels to watch (tomorrow)

{{ technical_levels_section }}



## 6. Analyst outlook for tomorrow

{{ outlook_section }}



## 7. Trade ideas (tactical)

{{ trade_ideas_section }}


"""


#7. Rendering the Markdown report
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

def render_daily_note(
    snapshot: dict,
    narrative: dict,
    template_path: str = "templates",
    template_name: str = "daily_note.md.j2",
) -> str:
    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("daily_note.md.j2")

    context = {
        **snapshot,
        **narrative,  # headline_view, intraday text, outlook, etc.
    }

    return template.render(**context)

def save_markdown(content: str, output_dir: str = "reports") -> Path:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    today = datetime.today().strftime("%Y-%m-%d")
    path = Path(output_dir) / f"india_market_daily_{today}.md"
    path.write_text(content, encoding="utf-8")
    return path


#You’ll pass only the human bits (narrative, trade ideas) as narrative.
#Example:
def build_narrative() -> dict:
    return {
        "analyst_name": "Sourabh Malhotra",
        "desk_name": "Macro & Index Strategies",
        "headline_view": "Volatile session with a late recovery led by large caps...",
        "nifty_intraday": "Nifty opened weak, tested support near ..., then reversed...",
        "banknifty_intraday": "Bank Nifty remained range-bound with pressure in private banks...",
        "sensex_intraday": "Sensex mirrored Nifty with a strong close off the lows...",
        "breadth_notes": "Mid and small caps underperformed; advance–decline ratio remained negative...",
        "triggers_section": "Global risk-off, India–US trade headlines, Q3 IT earnings...",
        "technical_levels_section": "Nifty support at 25,500/25,400; resistance at 25,900/26,000...",
        "outlook_section": "Expect choppy, range-bound trade with a mild downside bias unless...",
        "trade_ideas_section": "Buy Nifty on dips near ..., short high-beta financials on rallies...",
    }



#8. Optional: Markdown → PDF
#Two easy options:
#Option A: pandoc via subprocess

#import subprocess

#def markdown_to_pdf(md_path: Path, pdf_path: Path | None = None):
#    if pdf_path is None:
#        pdf_path = md_path.with_suffix(".pdf")
#    subprocess.run(
#        ["pandoc", str(md_path), "-o", str(pdf_path)],
#        check=True
#    )
#    return pdf_path


#Option B: weasyprint
from markdown import markdown
from weasyprint import HTML

def markdown_to_pdf_weasy(md_path: Path, pdf_path: Path | None = None):
    if pdf_path is None:
        pdf_path = md_path.with_suffix(".pdf")
    md_text = md_path.read_text(encoding="utf-8")
    html = markdown(md_text, output_format="html5")
    HTML(string=html).write_pdf(str(pdf_path))
    return pdf_path



#9. Putting it all together
def main():
    # 1. Fetch data
    #indices = get_all_indices_snapshot()
    #flows = load_flows_from_csv("data/fii_dii_flows.csv")  # or None

    # 2. Build snapshot
    snapshot = build_market_snapshot(indices, flows)

    # 3. Add your narrative
    narrative = build_narrative()

    # 4. Render Markdown
    md_content = render_daily_note(snapshot, narrative)

    # 5. Save
    md_path = save_markdown(md_content)

    # 6. Optional: PDF
    # pdf_path = markdown_to_pdf_weasy(md_path)
    # print("Generated:", pdf_path)

if __name__ == "__main__":
    main()



#If you want, next step we can:
#- Lock down exact ticker mappings for all NSE indices you care about
#- Add sector indices (Nifty IT, Nifty Bank, Nifty Auto, etc.)
#- Wire in NSE option chain for automatic OI/level commentary
#Which part do you want to harden first—index universe, flows, or derivatives?
