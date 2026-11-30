import numpy as np
import pandas as pd
import streamlit as st

from core import ui
from core.bridge import DATA, Backend, BackendError
from core.ml import MileageModel

st.set_page_config(page_title="E20 Drive", page_icon="⛽", layout="wide")
ui.inject_css()
ui.topbar()
PAGES = list(ui.PAGE_TEXT)
page = st.radio('Navigate', PAGES, horizontal=True, label_visibility='collapsed')
ui.breadcrumb(page)


@st.cache_resource(show_spinner="Building C++ backend…")
def get_backend():
    return Backend()


@st.cache_resource(show_spinner="Training mileage model…")
def get_model():
    return MileageModel().fit()


@st.cache_data
def load_df():
    df = pd.read_csv(DATA)
    df["name"] = df["brand"] + " " + df["model"]
    return df


try:
    api = get_backend()
except BackendError as e:
    st.error(str(e))
    st.stop()

ml, df = get_model(), load_df()
_avg = float(np.mean(list(ml.predict_all(df, 2026).values())))
ui.hero(page, [("Vehicles", len(df), "in database"), ("Avg mileage drop", f"{_avg:.1f}%", "latest models on E20"),
               ("Model R²", f"{ml.r2:.2f}", "mileage predictor")],
        f"Latest-year models lose about {_avg:.1f}% mileage on E20. Use the tools below to see the exact rupee impact for your vehicle.")
LEVEL_ICON = {"ok": "✅", "warn": "⚠️", "bad": "⛔", "info": "ℹ️"}


def picker(key, with_year=True, default_year=2024):
    c = st.columns([1, 1, 1.4, 1])
    cat = c[0].selectbox("Category", ["All", "Bike", "Scooter", "Car"], key=f"{key}_cat")
    d = df if cat == "All" else df[df.category == cat]
    brand = c[1].selectbox("Brand", sorted(d.brand.unique()), key=f"{key}_brand_{cat}")
    model = c[2].selectbox("Model", d[d.brand == brand].model.tolist(), key=f"{key}_model_{cat}_{brand}")
    row = d[(d.brand == brand) & (d.model == model)].iloc[0]
    year = c[3].number_input("Model year", 2000, 2026, default_year, key=f"{key}_year") if with_year else 2026
    return row, int(year)



# ---------------------------------------------------------------- 1. E20 checker
if page == "E20 Checker":
    row, year = picker("chk")
    r = api.call("check", id=int(row.id), year=year)
    with st.container():
        ui.html(f'<div class="panel">{ui.badge(r["level"], LEVEL_ICON[r["level"]] + " " + r["status"])}'
                f'<h3 style="margin:14px 0 4px">{year} {r["name"]}</h3><p>{r["summary"]}</p>'
                f'<p><b>What to do:</b> {r["advice"]}</p></div>')
    ui.stats([("Category", r["category"], ""), ("Launched", r["launch_year"], "first model year"),
              ("E20-ready from", r["e20_ready_year"], "model year")])
    ui.html(f'<div class="panel"><b>Manufacturer guidelines</b><p style="margin:8px 0 0">{r["guideline"]}</p></div>')
    st.caption("Dataset is illustrative. Always verify with the manufacturer's official E20 notice or an authorised dealer.")

# ---------------------------------------------------------------- 2. mileage + cost
if page == "Mileage & Fuel Cost":
    row, year = picker("cost")
    c = st.columns(3)
    km = c[0].slider("Distance per month (km)", 100, 5000, 1000, 50)
    p10 = c[1].number_input("Petrol price E10 (₹/L)", 50.0, 200.0, 100.0, 0.5)
    p20 = c[2].number_input("E20 price (₹/L)", 50.0, 200.0, p10, 0.5)
    red, std = ml.predict(row, year)
    res = api.call("cost", id=int(row.id), year=year, reduction=round(red, 2), km_month=km, price=p10, e20_price=p20)
    ui.stats([("Predicted mileage drop", f"{red:.1f}%", f"± {std:.1f} (model spread)"),
              ("Mileage E10 → E20", f'{res["mileage_e10"]:.1f} → {res["mileage_e20"]:.1f}', "km/l"),
              ("Monthly fuel (E20)", ui.inr(res["cost_month_e20"]), f'{ui.inr(res["extra_month"])} vs E10'),
              ("Yearly fuel (E20)", ui.inr(res["cost_year_e20"]), f'{ui.inr(res["extra_year"])} vs E10')])
    a, b = st.columns(2)
    chart = pd.DataFrame({"Monthly": [res["cost_month_e10"], res["cost_month_e20"]],
                          "Yearly": [res["cost_year_e10"], res["cost_year_e20"]]}, index=["E10", "E20"])
    a.markdown("**Fuel spend: E10 vs E20 (₹)**")
    a.bar_chart(chart["Yearly"], color="#0b1de6")
    kms = np.arange(200, 5001, 200)
    extra = res["extra_year"] * kms / km
    b.markdown("**Extra yearly cost of E20 vs distance driven (₹)**")
    b.line_chart(pd.DataFrame({"Extra ₹/year": extra}, index=kms), color="#0b1de6")
    st.caption(f"ML model R² on held-out synthetic data: {ml.r2:.2f}. Estimates only; real mileage depends on riding style, load and road conditions.")

# ---------------------------------------------------------------- 3. X-ray
if page == "Vehicle X-Ray":
    row, year = picker("xray", with_year=False)
    red, _ = ml.predict(row, 2026)
    x = api.call("xray", id=int(row.id), reduction=round(red, 2))
    ui.stats([("Engine capacity", f'{x["engine_cc"]} cc', f'{x["cylinders"]} cylinder(s)'),
              ("Configuration", x["configuration"], ""), ("Cooling", x["cooling"], ""),
              ("Fuel tank", f'{x["tank_l"]:.1f} L', f'≈ {x["range_e20_km"]:.0f} km on E20')])
    c = st.columns(3)
    for col, h, t in zip(c, ["Cooling system", "Engine layout", "Fuel system: " + x["fuel_system"]],
                         [x["cooling_explainer"], x["config_explainer"], x["fuel_explainer"]]):
        with col:
            ui.html(f'<div class="panel"><b>{h}</b><p style="margin:8px 0 0;color:#475569">{t}</p></div>')
    ui.html('<div class="panel"><b>Did you know?</b>' + "".join(f'<div class="row"><span>{f}</span></div>' for f in x["did_you_know"]) + "</div>")

# ---------------------------------------------------------------- 4. maintenance
if page == "Maintenance":
    row, year = picker("mt")
    c = st.columns(3)
    odo = c[0].number_input("Current odometer (km)", 0, 500000, 12000, 500)
    last = c[1].number_input("Odometer at last service (km)", 0, 500000, 8000, 500)
    months = c[2].number_input("Months since last service", 0, 60, 5)
    m = api.call("maintenance", id=int(row.id), year=year, odo=int(odo), last_service=int(last), months=int(months))
    ui.stats([("Since last service", f'{m["km_since_service"]:,} km', ""), ("Overdue", m["overdue_count"], "tasks"),
              ("Due soon", m["due_soon_count"], "tasks")])
    cls = {"Overdue": "bad", "Due Soon": "warn", "OK": "ok"}
    rows = "".join(
        f'<div class="row"><div><div class="t">{i["task"]}</div><div class="n">{i["note"]}</div></div>'
        f'<div style="text-align:right">{ui.badge(cls[i["status"]], i["status"])}'
        f'<div class="n">next at {i["next_due_km"]:,} km' + (f' or {i["interval_months"]} mo' if i["interval_months"] else "") + '</div></div></div>'
        for i in m["items"])
    ui.html(f'<div class="panel">{rows}</div>')
    ui.html('<div class="panel"><b>E20 care tips</b>' + "".join(f'<div class="row"><span>{t}</span></div>' for t in m["e20_tips"]) + "</div>")

# ---------------------------------------------------------------- 5. recommend
if page == "Find My Vehicle":
    c = st.columns(5)
    cat = c[0].selectbox("Category", ["All", "Bike", "Scooter", "Car"], key="rc")
    top = {"All": 15.0, "Bike": 2.5, "Scooter": 1.5, "Car": 15.0}[cat]
    budget = c[1].slider("Max budget (₹ lakh)", 0.5, top, top if cat != "All" else 12.0, 0.1)
    km = c[2].slider("Distance / month (km)", 100, 5000, 1000, 50, key="rkm")
    price = c[3].number_input("Fuel price (₹/L)", 50.0, 200.0, 100.0, 0.5, key="rp")
    prio = c[4].selectbox("Priority", ["Balanced", "Best mileage", "Lowest running cost", "E20 safety"])
    red_map = ml.predict_all(df, 2026)
    red_arg = ",".join(f"{k}:{v}" for k, v in red_map.items())
    recs = api.call("recommend", category=cat, budget=budget, km_month=km, price=price, priority=prio, red=red_arg, limit=8)
    if not recs:
        st.warning("No vehicles match this budget and category. Try raising the budget.")
    else:
        for i, v in enumerate(recs[:3], 1):
            lvl = {0: "ok", 1: "warn", 2: "bad"}.get(v["e20_code"], "info")
            ui.html(f'<div class="panel" style="display:flex;gap:18px;align-items:center"><div class="rank">{i}</div>'
                    f'<div style="flex:1"><b style="font-size:20px">{v["name"]}</b> &nbsp;{ui.badge(lvl, v["e20_status"])}'
                    f'<div class="n" style="color:#64748b">{v["category"]} · ₹{v["price_lakh"]:.2f} lakh · {v["mileage_e20"]:.1f} km/l on E20 · '
                    f'running cost {ui.inr(v["yearly_total"])}/yr</div></div><div style="text-align:right"><div class="rank" style="font-size:30px">{v["score"]:.0f}</div>'
                    f'<div class="n" style="color:#64748b">match score</div></div></div>')
        st.markdown("#### Compare vehicles")
        names = {v["id"]: v["name"] for v in recs}
        pick = st.multiselect("Choose up to 4 to compare", list(names), default=list(names)[:3], format_func=names.get, max_selections=4)
        if pick:
            cmp = pd.DataFrame(api.call("compare", ids=",".join(map(str, pick)), km_month=km, price=price, red=red_arg))
            show = pd.DataFrame({
                "Vehicle": cmp["name"], "Price (₹ lakh)": cmp["price_lakh"], "E20 status": cmp["e20_status"],
                "Mileage E10 (km/l)": cmp["mileage_e10"], "Mileage E20 (km/l)": cmp["mileage_e20"],
                "Yearly fuel (₹)": cmp["yearly_fuel"].round(0), "Yearly maintenance (₹)": cmp["yearly_maint"].round(0),
                "5-year ownership cost (₹)": cmp["five_year_cost"].round(0)}).set_index("Vehicle")
            st.dataframe(show.T.astype(str), width="stretch")
            st.markdown("**Yearly running cost (fuel + maintenance)**")
            st.bar_chart(cmp.set_index("name")[["yearly_fuel", "yearly_maint"]], color=["#0b1de6", "#94a3b8"])

ui.html('<div class="note">Sample data for learning purposes. Prices, mileage and E20 status are approximate: confirm with the manufacturer before deciding.</div>')
