"""Look & feel: modelled on a clean 'SheetWise AI' style SaaS page
(top bar, centred nav row, breadcrumb band, left headline + right preview card)."""
import streamlit as st

BLUE = "#2347e6"
GRADIENT = "linear-gradient(135deg,#1d4ed8,#4f46e5)"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, [class*="css"] {{ font-family:'Inter','Segoe UI',sans-serif; color:#0f172a; }}
.stApp {{ background:linear-gradient(120deg,#ffffff 0%,#f7f9ff 55%,#effbf4 100%); }}
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stSidebar"] {{ display:none; }}
.block-container {{ padding-top:1.2rem !important; max-width:1260px; }}

/* top bar */
.topbar {{ display:flex; justify-content:space-between; align-items:center; padding:6px 0 18px; border-bottom:1px solid #e8edf6; }}
.logo {{ display:flex; align-items:center; gap:12px; font-weight:700; font-size:30px; letter-spacing:-.8px; }}
.logo b {{ color:#1fa2ff; font-weight:700; }}
.logo-mark {{ width:34px; height:34px; border-radius:9px; background:{GRADIENT}; display:flex; align-items:center; justify-content:center; font-size:19px; }}
.btn {{ display:inline-block; padding:13px 22px; border-radius:14px; font-weight:600; font-size:16px; border:1px solid #e3e8f3; background:#fff; box-shadow:0 1px 3px rgba(15,23,42,.05); }}
.btn.primary {{ background:{GRADIENT}; color:#fff; border:0; box-shadow:0 8px 20px rgba(59,76,230,.28); }}
.top-actions {{ display:flex; gap:14px; align-items:center; }}

/* nav row = st.radio */
div[data-testid="stRadio"] {{ padding:6px 0 0; }}
div[data-testid="stRadio"] > div {{ width:100%; }}
div[data-testid="stRadio"] [role="radiogroup"] {{ width:100%; display:flex; justify-content:center !important; gap:40px; }}
label[data-testid="stRadioOption"] > div > div:first-child {{ display:none; }}
label[data-testid="stRadioOption"] p {{ font-weight:600; font-size:17px; color:#1e293b; }}
label[data-testid="stRadioOption"] {{ padding:8px 2px; border-bottom:3px solid transparent; cursor:pointer; }}
label[data-testid="stRadioOption"][data-selected="true"] {{ border-bottom-color:{BLUE}; }}
label[data-testid="stRadioOption"][data-selected="true"] p {{ color:{BLUE}; }}

/* breadcrumb band */
.crumbs {{ background:#f2f5fc; border-top:1px solid #e8edf6; border-bottom:1px solid #e8edf6; padding:14px 0; font-weight:600; font-size:15px;
  width:100vw; position:relative; left:50%; margin-left:-50vw; }}
.crumbs .in {{ max-width:1260px; margin:0 auto; padding:0 5rem; color:#334155; }}
.crumbs a {{ color:{BLUE}; text-decoration:none; }} .crumbs span.sep {{ color:#94a3b8; margin:0 10px; }}

/* hero */
.hero {{ display:grid; grid-template-columns:1.1fr 1fr; gap:48px; align-items:center; padding:54px 0 26px; }}
.eyebrow {{ color:{BLUE}; font-weight:700; letter-spacing:.2em; font-size:14px; margin-bottom:22px; }}
.hero h1 {{ font-size:64px; line-height:1.08; font-weight:600; letter-spacing:-2px; margin:0 0 24px; color:#0b1220; }}
.hero p.sub {{ font-size:20px; line-height:1.65; color:#64748b; max-width:640px; margin:0 0 26px; }}
.checks {{ font-weight:600; font-size:15px; color:#1e293b; display:flex; flex-wrap:wrap; gap:8px 26px; }}
.preview {{ background:#fff; border:1px solid #e3e9f6; border-radius:30px; padding:30px; box-shadow:0 20px 50px rgba(59,76,230,.08); }}
.preview .ph {{ display:flex; justify-content:space-between; font-weight:700; font-size:14px; color:#1e293b; margin-bottom:22px; }}
.preview .ph span {{ font-weight:500; color:#64748b; }}
.kpis {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; }}
.kpi {{ background:#f5f7fc; border-radius:18px; padding:20px; }}
.kpi .k {{ font-size:14px; color:#64748b; }} .kpi .n {{ font-size:34px; font-weight:700; letter-spacing:-1px; margin:8px 0 6px; }}
.kpi .d {{ font-size:13px; font-style:italic; color:#64748b; }}
.insight {{ background:#eaf0ff; border-radius:18px; padding:20px 22px; margin-top:20px; color:#475569; line-height:1.6; }}
.insight b {{ color:#334155; }}

/* content blocks */
.stat {{ background:#fff; border:1px solid #e8edf6; border-radius:20px; padding:20px 22px; height:100%; box-shadow:0 6px 18px rgba(15,23,42,.04); }}
.stat .l {{ color:#64748b; font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.08em; }}
.stat .v {{ font-size:30px; font-weight:700; letter-spacing:-1px; margin-top:4px; }}
.stat .s {{ font-size:13px; color:#64748b; font-style:italic; }}
.badge {{ display:inline-block; padding:7px 16px; border-radius:999px; font-weight:700; font-size:15px; }}
.ok {{ background:#dcfce7; color:#166534; }} .warn {{ background:#fef3c7; color:#92400e; }}
.bad {{ background:#fee2e2; color:#991b1b; }} .info {{ background:#e0e7ff; color:#3730a3; }}
.panel {{ background:#fff; border:1px solid #e8edf6; border-radius:22px; padding:22px 26px; margin:16px 0; box-shadow:0 6px 18px rgba(15,23,42,.04); }}
.row {{ display:flex; justify-content:space-between; align-items:center; gap:16px; padding:12px 0; border-bottom:1px solid #f1f5f9; }}
.row:last-child {{ border-bottom:0; }} .row .t {{ font-weight:600; }} .row .n {{ color:#64748b; font-size:13px; }}
.rank {{ font-size:34px; font-weight:300; color:{BLUE}; min-width:46px; }}
.note {{ color:#64748b; font-size:13px; text-align:center; margin:34px 0 10px; }}
.stButton>button {{ background:{GRADIENT}; color:#fff; border:0; border-radius:14px; padding:.65rem 1.6rem; font-weight:600; }}
div[data-baseweb="select"]>div, .stNumberInput input {{ border-radius:12px !important; }}
@media (max-width:900px) {{ .hero {{ grid-template-columns:1fr; }} .hero h1 {{ font-size:40px; }} .kpis {{ grid-template-columns:1fr; }} }}
</style>
"""

PAGE_TEXT = {
    "E20 Checker": ("E20 COMPATIBILITY", "Does Your Vehicle Support E20 Petrol?",
                    "Search by brand, model and year to see the compatibility status and what the manufacturer recommends."),
    "Mileage & Fuel Cost": ("AI MILEAGE PREDICTION", "Mileage & Fuel Cost on E20",
                    "A machine-learning model estimates the mileage change; the C++ engine turns it into monthly and yearly rupees."),
    "Vehicle X-Ray": ("VEHICLE X-RAY", "See What Is Inside Your Vehicle",
                    "Engine capacity, cylinders, cooling system and fuel tank explained in plain language."),
    "Maintenance": ("SERVICE REMINDERS", "Stay Ahead of Every Service",
                    "Enter your odometer and last service to get overdue and upcoming jobs, with E20 care tips."),
    "Find My Vehicle": ("VEHICLE SUGGESTION", "Pick the Right Vehicle for 2026",
                    "Filter by budget and category, then compare E20 status, mileage, fuel cost and maintenance."),
}


def html(s: str):
    """Render HTML without Streamlit's markdown turning indented lines into code blocks."""
    st.markdown(" ".join(l.strip() for l in s.splitlines()), unsafe_allow_html=True)


def inject_css():
    html(CSS)


def topbar():
    html("""<div class="topbar"><div class="logo"><div class="logo-mark">&#9981;</div>E20 Drive <b>AI</b></div>
    <div class="top-actions"><span class="btn">&#127760; EN</span><span class="btn">Sample data</span><span class="btn primary">E20 Ready</span></div></div>""")


def breadcrumb(page):
    html(f'<div class="crumbs"><div class="in"><a>Home</a><span class="sep">&rsaquo;</span><a>Tools</a><span class="sep">&rsaquo;</span>{page}</div></div>')


def hero(page, kpis, insight):
    eyebrow, heading, sub = PAGE_TEXT[page]
    cards = "".join(f'<div class="kpi"><div class="k">{k}</div><div class="n">{n}</div><div class="d">{d}</div></div>' for k, n, d in kpis)
    html(f"""<div class="hero"><div><div class="eyebrow">{eyebrow}</div><h1>{heading}</h1><p class="sub">{sub}</p>
    <div class="checks"><span>&#10003; E20 compatibility</span><span>&#10003; AI mileage</span><span>&#10003; Fuel cost</span><span>&#10003; Maintenance</span></div></div>
    <div class="preview"><div class="ph">E20 DRIVE OVERVIEW<span>E20 Drive AI</span></div><div class="kpis">{cards}</div>
    <div class="insight"><b>Quick insight</b> {insight}</div></div></div>""")


def stat(label, value, sub=""):
    return f'<div class="stat"><div class="l">{label}</div><div class="v">{value}</div><div class="s">{sub}</div></div>'


def stats(items):
    for col, (l, v, s) in zip(st.columns(len(items)), items):
        with col:
            html(stat(l, v, s))


def badge(level, text):
    return f'<span class="badge {level}">{text}</span>'


def inr(x):
    return "&#8377;{:,.0f}".format(x)
