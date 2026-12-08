from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Apollo | Healthcare Intelligence", page_icon="✦", layout="wide", initial_sidebar_state="expanded")

BASE = Path(__file__).parent
PKL = BASE / "apollo_clean.pkl"
DOCTORS_CSV = BASE / "apollo_doctors_dim.csv"

# ───────────────────────── Design tokens ─────────────────────────
INK = "#08151E"      # page
PANEL = "#0E2230"    # cards / charts
PANEL_2 = "#12293A"  # hover / menus
LINE = "#1B3647"     # hairlines
GRID = "#16303F"     # chart gridlines
TEXT = "#E6EEF3"
MUTED = "#8EA5B4"
FAINT = "#5E7788"
TEAL = "#34C9B0"     # healthy / revenue
BLUE = "#7C9CFF"     # volume / neutral
AMBER = "#E7B65C"    # waiting / patient cost
CORAL = "#F2677A"    # risk / no-show
VIOLET = "#B58CFF"
PINK = "#E58BC3"
FONT = "Instrument Sans, system-ui, sans-serif"
COLORWAY = [TEAL, BLUE, AMBER, CORAL, VIOLET, "#5ED0F2", "#A3D977", "#F59E7B", MUTED, PINK]
BLUE_SCALE = [[0, "#2B4F7A"], [1, "#9DB6FF"]]
STATUS_COLORS = {"Completed": TEAL, "No-Show": CORAL, "Cancelled": AMBER, "Scheduled": BLUE}
LEVEL_COLORS = {"Above overall": CORAL, "At or below overall": BLUE}

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = COLORWAY
px.defaults.color_continuous_scale = BLUE_SCALE

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Instrument+Sans:wght@400;500;600;700&display=swap');

:root {
  --ink:#08151E; --panel:#0E2230; --panel2:#12293A; --line:#1B3647;
  --text:#E6EEF3; --muted:#8EA5B4; --faint:#5E7788;
  --teal:#34C9B0; --coral:#F2677A; --amber:#E7B65C; --blue:#7C9CFF;
  color-scheme:dark;
}
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp button,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"] {
  font-family:'Instrument Sans',system-ui,sans-serif;
}
.stApp { background:var(--ink); color:var(--text); }
.stApp header[data-testid="stHeader"] { background:transparent; }
footer, [data-testid="stFooter"] { visibility:hidden; }
* { scrollbar-color:#2A4A5E transparent; scrollbar-width:thin; }
.block-container { padding:2.2rem 2.6rem 4rem; max-width:1560px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] { background:#07121A; border-right:1px solid var(--line); }
.brand { padding:8px 4px 6px; }
.brand-row { display:flex; align-items:center; gap:11px; }
.brand-name { font-family:'Fraunces',serif; font-size:27px; font-weight:500; letter-spacing:-.02em; color:var(--text); }
.brand-sub { font-size:12.5px; color:var(--faint); margin-top:3px; }
.side-label { font-size:12px; font-weight:600; color:var(--faint); margin:26px 4px 8px; }
.side-foot { font-size:12.5px; color:var(--muted); margin-top:22px; padding:14px 4px 0; border-top:1px solid var(--line); line-height:1.5; }
.side-foot b { color:var(--text); font-weight:600; }

[data-testid="stSidebar"] .stRadio [role="radiogroup"] { gap:2px; }
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] {
  width:100%; margin:0; padding:9px 12px; border-radius:8px;
  border-left:2px solid transparent; transition:background .15s ease;
}
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] > div:not(:has([data-testid="stMarkdownContainer"])) { display:none; }
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:hover { background:rgba(255,255,255,.04); }
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:has(input:checked) {
  background:rgba(52,201,176,.09); border-left-color:var(--teal);
}
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] p { font-size:14px; font-weight:500; color:var(--muted); }
[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:has(input:checked) p { color:var(--text); font-weight:600; }

[data-testid="stSidebar"] .stMultiSelect label p { font-size:12.5px; font-weight:500; color:var(--muted); }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:var(--panel); border:1px solid var(--line); border-radius:8px;
  max-height:112px; overflow-y:auto;
}
[data-testid="stSidebar"] [data-baseweb="tag"] { background:rgba(52,201,176,.14) !important; border-radius:6px; }
[data-testid="stSidebar"] [data-baseweb="tag"] span { color:#BDEFE5 !important; font-size:12px; }
[data-baseweb="popover"] [data-baseweb="menu"] { background:var(--panel2); }

/* ── Masthead: the one expressive moment (ECG trace draws once) ── */
.masthead {
  position:relative; overflow:hidden;
  padding:2px 0 26px; margin-bottom:24px; border-bottom:1px solid var(--line);
}
.masthead .mast-title {
  font-family:'Fraunces',serif !important; font-weight:500; font-size:40px; line-height:1.08;
  letter-spacing:-.025em; color:var(--text) !important; margin:0 0 10px;
}
.masthead .lede { font-size:16px; color:var(--muted) !important; margin:0 0 8px !important; max-width:62ch; }
.masthead .scope { font-size:13px; color:var(--faint) !important; margin:0 !important; }
.masthead .scope b { color:var(--text); font-weight:600; }
.pulse {
  position:absolute; right:0; top:50%; transform:translateY(-58%);
  width:min(560px,55%); height:90px; pointer-events:none;
  -webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 55%);
  mask-image:linear-gradient(90deg,transparent 0%,#000 55%);
}
.pulse path {
  fill:none; stroke:var(--teal); stroke-width:2; stroke-linecap:round; stroke-linejoin:round;
  stroke-dasharray:1400; stroke-dashoffset:1400;
  animation:trace 2.4s cubic-bezier(.3,.6,.3,1) .1s forwards;
}
@keyframes trace { to { stroke-dashoffset:0; } }
@media (prefers-reduced-motion:reduce) { .pulse path { animation:none; stroke-dashoffset:0; } }

/* ── KPI strip: one panel, hairline dividers ── */
.kpis {
  display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:1px;
  background:var(--line); border:1px solid var(--line); border-radius:14px; overflow:hidden; margin-bottom:6px;
}
.kpi { background:var(--panel); padding:20px 24px 18px; }
.kpi-label { font-size:13px; font-weight:500; color:var(--muted); }
.kpi-value {
  font-family:'Fraunces',serif; font-size:36px; font-weight:500; line-height:1.15; letter-spacing:-.025em;
  margin-top:8px; color:var(--text); font-variant-numeric:lining-nums tabular-nums;
}
.kpi.risk .kpi-value { color:var(--coral); }
.kpi.good .kpi-value { color:var(--teal); }
.kpi-sub { font-size:12px; color:var(--faint); margin-top:4px; min-height:16px; }

/* ── Section titles with a rule ── */
.section {
  display:flex; align-items:center; gap:14px; margin:36px 0 14px;
  font-family:'Fraunces',serif; font-size:21px; font-weight:500; letter-spacing:-.01em; color:var(--text);
}
.section:after { content:""; flex:1; height:1px; background:var(--line); }

/* ── Charts, tables, alerts ── */
div[data-testid="stPlotlyChart"] {
  background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:10px 10px 4px;
}
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
div[data-testid="stAlert"] { background:var(--panel); border:1px solid var(--line); border-radius:10px; }

@media (max-width:900px) {
  .block-container { padding:1.2rem 1rem 3rem; }
  .masthead .mast-title { font-size:30px; }
  .pulse { display:none; }
  .kpi-value { font-size:29px; }
}
</style>
""", unsafe_allow_html=True)


# ───────────────────────── Data ─────────────────────────
APPOINTMENTS_CSV = BASE / "apollo_appointments_fact.csv"
DOCTORS_CSV = BASE / "apollo_doctors_dim.csv"

@st.cache_data(show_spinner="Loading and preparing Apollo appointment data...")
def load_data():
    """Build the dashboard dataset directly from CSV; no pickle file is required.

    This is the deployment-safe equivalent of build_data.py. It preserves the
    notebook's missing-value labels and validates the many-to-one doctor join.
    """
    missing_files = [
        path.name for path in (APPOINTMENTS_CSV, DOCTORS_CSV) if not path.exists()
    ]
    if missing_files:
        raise FileNotFoundError(
            "Required data file(s) missing: " + ", ".join(missing_files)
            + ". Keep both CSV files in the same folder as app.py."
        )

    appointments = pd.read_csv(APPOINTMENTS_CSV, low_memory=False)
    doctors = pd.read_csv(DOCTORS_CSV, low_memory=False)

    required_appointment_columns = {"appointment_id", "doctor_id", "appointment_date", "booking_date"}
    required_doctor_columns = {"doctor_id", "experience_years"}
    missing_appointment_columns = sorted(required_appointment_columns - set(appointments.columns))
    missing_doctor_columns = sorted(required_doctor_columns - set(doctors.columns))
    if missing_appointment_columns or missing_doctor_columns:
        details = []
        if missing_appointment_columns:
            details.append("appointments CSV missing: " + ", ".join(missing_appointment_columns))
        if missing_doctor_columns:
            details.append("doctors CSV missing: " + ", ".join(missing_doctor_columns))
        raise ValueError("Invalid CSV schema. " + "; ".join(details))

    appointments["appointment_date"] = pd.to_datetime(appointments["appointment_date"], errors="coerce")
    appointments["booking_date"] = pd.to_datetime(appointments["booking_date"], errors="coerce")
    doctors["experience_years"] = pd.to_numeric(doctors["experience_years"], errors="coerce")

    # Keep the same category labels used by the supplied build_data.py.
    notebook_fill_values = {
        "patient_chronic_condition": "No Condition",
        "membership_type": "Non-Member",
        "cancellation_reason": "Not Cancelled",
        "insurance_provider": "Uninsured",
    }
    for column, value in notebook_fill_values.items():
        if column in appointments.columns:
            appointments[column] = appointments[column].fillna(value)

    # Prefix doctor attributes so appointment and doctor fields remain distinct.
    merged = appointments.merge(
        doctors.add_prefix("doctor_"),
        left_on="doctor_id",
        right_on="doctor_doctor_id",
        how="left",
        validate="many_to_one",
    ).drop(columns=["doctor_doctor_id"], errors="ignore")

    if "doctor_experience_years" not in merged.columns:
        raise ValueError("Doctor join did not produce doctor_experience_years; check doctor IDs in both CSV files.")

    return merged, doctors

try:
    df, doctors = load_data()
except Exception as exc:
    st.error(f"Unable to load dashboard data: {exc}")
    st.stop()

# ───────────────────────── Helpers ─────────────────────────
try:
    NEW_ST = tuple(int(p) for p in st.__version__.split(".")[:2]) >= (1, 50)
except Exception:
    NEW_ST = False

def stretch(fn, *args, **kwargs):
    """Full-width rendering that works on both old and new Streamlit."""
    if NEW_ST:
        return fn(*args, width="stretch", **kwargs)
    return fn(*args, use_container_width=True, **kwargs)

def fmt_num(v):
    return f"{v:,.0f}"

def fmt_money(v):
    return f"₹{v/10000000:.2f} Cr" if abs(v) >= 1e7 else (f"₹{v/100000:.2f} L" if abs(v) >= 1e5 else f"₹{v:,.0f}")

def kpi_strip(items):
    """items: (label, value, sub="", tone="")  tone is "risk" or "good"."""
    cells = ""
    for it in items:
        label, value = it[0], it[1]
        sub = it[2] if len(it) > 2 else ""
        tone = it[3] if len(it) > 3 else ""
        cells += f'<div class="kpi {tone}"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>'
    st.markdown(f'<div class="kpis">{cells}</div>', unsafe_allow_html=True)

PULSE = ('<svg class="pulse" viewBox="0 0 600 90" preserveAspectRatio="xMaxYMid meet" aria-hidden="true">'
         '<path d="M0,50 L130,50 L138,44 L146,50 L200,50 L206,54 L214,10 L224,78 L232,50 L310,50 L320,40 L332,50 '
         'L440,50 L446,54 L454,10 L464,78 L472,50 L600,50"/></svg>')

SCOPE = ""
def header(title, lede):
    st.markdown(f'<div class="masthead">{PULSE}<div class="mast-title" role="heading" aria-level="1">{title}</div><p class="lede">{lede}</p><p class="scope">{SCOPE}</p></div>', unsafe_allow_html=True)

def section(title):
    st.markdown(f'<div class="section">{title}</div>', unsafe_allow_html=True)

def chart(fig, height=360, ref=None, legend=True, center=None):
    """Applies the shared look to every Plotly figure and renders it."""
    trace_types = {t.type for t in fig.data}
    is_pie = "pie" in trace_types
    horiz = any(getattr(t, "orientation", None) == "h" for t in fig.data)

    fig.update_layout(
        height=height,
        margin=dict(l=14, r=18, t=62, b=44 if is_pie else 16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=MUTED),
        title=dict(font=dict(family=FONT, size=15, color=TEXT), x=0.02, xanchor="left"),
        legend=dict(
            title=dict(font=dict(family=FONT, size=11, color=FAINT)),
            font=dict(family=FONT, size=12, color=MUTED),
            bgcolor="rgba(0,0,0,0)", borderwidth=0,
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
        ),
        showlegend=legend,
        colorway=COLORWAY,
        coloraxis_showscale=False,
        bargap=0.32,
        hoverlabel=dict(bgcolor=PANEL_2, bordercolor=LINE, font=dict(family=FONT, size=12, color=TEXT)),
    )
    fig.update_xaxes(
        showgrid=False, zeroline=False, linecolor=LINE,
        tickfont=dict(family=FONT, color=MUTED, size=11),
        title_font=dict(family=FONT, color=FAINT, size=12),
    )
    fig.update_yaxes(
        gridcolor=GRID, zeroline=False, showline=False,
        tickfont=dict(family=FONT, color=MUTED, size=11),
        title_font=dict(family=FONT, color=FAINT, size=12),
    )

    if trace_types == {"bar"}:
        if horiz:
            # biggest bar on top, grid on the value axis, no redundant category title
            fig.update_yaxes(categoryorder="total ascending", showgrid=False, title_text=None)
            fig.update_xaxes(showgrid=True, gridcolor=GRID)
        else:
            fig.update_xaxes(title_text=None)

    if is_pie:
        fig.update_traces(
            domain=dict(x=[0.05, 0.95], y=[0.12, 0.90]),
            marker=dict(line=dict(color=PANEL, width=3)),
            textinfo="percent", insidetextorientation="horizontal",
            textfont=dict(family=FONT, size=12, color="#06121A"),
        )
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=0, xanchor="center", x=0.5))

    if center:
        fig.add_annotation(
            text=f'<span style="font-size:26px;color:{TEXT}">{center[0]}</span><br><span style="font-size:12px;color:{MUTED}">{center[1]}</span>',
            x=0.5, y=0.51, xref="paper", yref="paper", showarrow=False, font=dict(family=FONT),
        )

    if ref is not None:
        note = dict(text=f"Overall {ref:.1f}%", font=dict(family=FONT, color=AMBER, size=11), bgcolor=PANEL, borderpad=2)
        line = dict(color=AMBER, width=1.2, dash="dot")
        if horiz:
            fig.add_vline(x=ref, line=line, annotation=note, annotation_position="top")
        else:
            fig.add_hline(y=ref, line=line, annotation=note, annotation_position="top left")

    stretch(st.plotly_chart, fig, config={"displaylogo": False, "displayModeBar": False})

def outcome_rate(data, by):
    valid = data[data["appointment_status"].isin(["Completed", "No-Show", "Cancelled"])]
    if valid.empty:
        return pd.DataFrame(columns=[by, "appointments", "no_shows", "no_show_rate"])
    out = valid.groupby(by, dropna=False).agg(appointments=("appointment_id", "count"), no_shows=("no_show_flag", "sum")).reset_index()
    out["no_show_rate"] = np.where(out["appointments"] > 0, out["no_shows"] / out["appointments"] * 100, 0)
    return out.sort_values("no_show_rate", ascending=False)

def completed(data):
    return data[data["appointment_status"].eq("Completed")].copy()

def rate_bar(x, cat, title, horizontal=False, height=360):
    """No-show rate by one dimension. Bars above the overall rate turn coral."""
    x = x.copy()
    x["Vs overall"] = np.where(x["no_show_rate"] > noshow_rate, "Above overall", "At or below overall")
    labels = {cat: cat.replace("_", " ").capitalize(), "no_show_rate": "No-show rate (%)", "Vs overall": "Compared with overall"}
    # Build hover fields from the actual aggregation schema. Different notebook
    # analyses use either `appointments` or `total_appointments`.
    hover = {}
    for candidate in ("appointments", "total_appointments", "no_shows"):
        if candidate in x.columns:
            hover[candidate] = ":,"
    if "no_show_rate" in x.columns:
        hover["no_show_rate"] = ":.1f"
    hover["Vs overall"] = False
    if horizontal:
        fig = px.bar(x.sort_values("no_show_rate"), x="no_show_rate", y=cat, orientation="h", color="Vs overall",
                     color_discrete_map=LEVEL_COLORS, title=title, labels=labels, hover_data=hover)
        height = max(height, 30 * len(x) + 130)
    else:
        fig = px.bar(x, x=cat, y="no_show_rate", color="Vs overall",
                     color_discrete_map=LEVEL_COLORS, title=title, labels=labels, hover_data=hover)
    chart(fig, height=height, ref=noshow_rate)


# ───────────────────────── Sidebar ─────────────────────────
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-row">'
        f'<svg width="28" height="18" viewBox="0 0 26 16" aria-hidden="true"><path d="M0,9 H7 L10,2 L14,15 L17,9 H26" fill="none" stroke="{TEAL}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '<span class="brand-name">Apollo</span></div>'
        '<div class="brand-sub">Appointment intelligence</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="side-label">Workspace</div>', unsafe_allow_html=True)
    page = st.radio("Workspace", ["Business Overview", "No-Show Analysis", "Reminders & Engagement", "Patient Segmentation", "Financial Performance", "Doctor & Service Quality"], label_visibility="collapsed")
    st.markdown('<div class="side-label">Filters</div>', unsafe_allow_html=True)
    years = sorted(df["appointment_year"].dropna().unique().tolist())
    sel_years = st.multiselect("Appointment year", years, default=years)
    cities = sorted(df["city"].dropna().unique().tolist())
    sel_cities = st.multiselect("City", cities, default=cities)
    specialties = sorted(df["specialty"].dropna().unique().tolist())
    sel_specs = st.multiselect("Specialty", specialties, default=specialties)
    statuses = sorted(df["appointment_status"].dropna().unique().tolist())
    sel_status = st.multiselect("Appointment status", statuses, default=statuses)

f = df[df["appointment_year"].isin(sel_years) & df["city"].isin(sel_cities) & df["specialty"].isin(sel_specs) & df["appointment_status"].isin(sel_status)].copy()

st.sidebar.markdown(
    f'<div class="side-foot"><b>{len(f):,}</b> of {len(df):,} appointments selected.<br>Source: appointments joined with the doctor dimension.</div>',
    unsafe_allow_html=True,
)

if f.empty:
    st.warning("No appointments match these filters. Widen the filters in the sidebar.")
    st.stop()

c = completed(f)
eligible = f[f["appointment_status"].isin(["Completed", "No-Show", "Cancelled"])]
noshow_rate = (eligible["appointment_status"].eq("No-Show").sum() / len(eligible) * 100) if len(eligible) else 0
total_revenue = c["revenue_realized"].sum() if "revenue_realized" in c else 0
currency = "INR"

try:
    _yrs = f["appointment_year"].dropna()
    _y0, _y1 = int(_yrs.min()), int(_yrs.max())
    _span = str(_y0) if _y0 == _y1 else f"{_y0} to {_y1}"
    _n_city = f["city"].nunique()
    SCOPE = f'<b>{len(f):,}</b> appointments in view, across {_n_city} {"city" if _n_city == 1 else "cities"}, {_span}'
except Exception:
    SCOPE = f"<b>{len(f):,}</b> appointments in view"


# ───────────────────────── Pages ─────────────────────────
if page == "Business Overview":
    header("Healthcare Intelligence", "Appointment trends, outcomes and booking-channel contribution.")
    booking = f["booking_channel"].value_counts().rename_axis("Channel").reset_index(name="Appointments")
    booking["Percentage"] = booking["Appointments"] / booking["Appointments"].sum() * 100
    kpi_strip([
        ("Total patients", fmt_num(f["patient_id"].nunique()), "Unique patient IDs"),
        ("Total doctors", fmt_num(f["doctor_id"].nunique()), "Unique doctor IDs"),
        ("Total appointments", fmt_num(f["appointment_id"].count()), "Filtered appointment records"),
        ("Average patient age", f'{f["patient_age"].mean():.2f} years'),
        ("Avg satisfaction", f'{c["patient_satisfaction_score"].mean():.2f}' if len(c) else "—", "Completed appointments only"),
    ])
    section("Appointment volume trend")
    dated = f.dropna(subset=["appointment_date"]).copy()
    monthly = dated.groupby(dated["appointment_date"].dt.to_period("M"))["appointment_id"].nunique().sort_index().rename("Appointments").reset_index()
    monthly["Month"] = monthly["appointment_date"].astype(str)
    quarterly = dated.groupby(dated["appointment_date"].dt.to_period("Q"))["appointment_id"].nunique().sort_index().rename("Appointments").reset_index()
    quarterly["Quarter"] = quarterly["appointment_date"].astype(str)
    a, b = st.columns([1.7, 1])
    with a:
        fig = px.line(monthly, x="Month", y="Appointments", markers=True, title="Monthly Appointment Volume (2022–2024)", color_discrete_sequence=[TEAL])
        fig.update_traces(line=dict(width=2.2, color=TEAL))
        fig.update_xaxes(nticks=12)
        chart(fig)
    with b:
        chart(px.bar(quarterly, x="Quarter", y="Appointments", title="Quarterly Appointment Volume (2022–2024)", color_discrete_sequence=[BLUE]))
    a, b = st.columns(2)
    with a:
        section("Appointment outcome distribution")
        status = f["appointment_status"].value_counts().rename_axis("Status").reset_index(name="Appointments")
        status["Percentage"] = status["Appointments"] / status["Appointments"].sum() * 100
        chart(px.pie(status, names="Status", values="Appointments", color="Status", color_discrete_map=STATUS_COLORS, hole=.62, title="Appointment Status Distribution"), center=(fmt_num(len(f)), "appointments"))
        stretch(st.dataframe, status.round(2), hide_index=True)
    with b:
        section("Booking channel volume and mix")
        chart(px.bar(booking, x="Channel", y="Appointments", title="Appointment Volume by Booking Channel", color_discrete_sequence=[BLUE]))
        chart(px.pie(booking, names="Channel", values="Percentage", hole=.58, title="Booking Channel Mix (%)"), center=("100%", "channel mix"))
        stretch(st.dataframe, booking.round(2), hide_index=True)

elif page == "No-Show Analysis":
    header("No-Show Analysis", "No-show rates calculated on non-Scheduled appointments, matching the notebook.")
    ns = f[f["appointment_status"].ne("Scheduled")].copy()
    overall = ns["no_show_flag"].mean() * 100 if len(ns) else 0
    kpi_strip([
        ("Overall no-show rate", f"{overall:.2f}%", "Scheduled appointments excluded", "risk"),
        ("Eligible appointments", fmt_num(len(ns)), "Completed + No-Show + Cancelled"),
        ("No-show appointments", fmt_num(ns["no_show_flag"].sum()), "Non-Scheduled records"),
        ("Negative lead days", fmt_num((ns["booking_lead_days"] < 0).sum()), "Notebook data-quality check"),
    ])
    # Use exactly the notebook's no_show_flag mean on new_df (Scheduled excluded).
    def notebook_rate(data, col):
        out = data.groupby(col, dropna=False)["no_show_flag"].agg(appointments="count", no_shows="sum", no_show_rate="mean").reset_index()
        out["no_show_rate"] *= 100
        return out.sort_values("no_show_rate", ascending=False)
    section("No-show rate by specialty and city")
    a, b = st.columns(2)
    with a:
        rate_bar(notebook_rate(ns, "specialty"), "specialty", "No-Show Rate by Specialty", horizontal=True)
    with b:
        rate_bar(notebook_rate(ns, "city"), "city", "No-Show Rate by City", horizontal=True)
    section("Booking lead-time impact")
    ns["booking_lead_bucket"] = pd.cut(ns["booking_lead_days"], bins=[-1, 0, 2, 7, 14, 30], labels=["Same day", "1-2 days", "3-7 days", "8-14 days", "15-30 days"], include_lowest=True)
    lead = ns.groupby("booking_lead_bucket", observed=False)["no_show_flag"].agg(appointments="count", no_show_rate="mean").reset_index()
    lead["no_show_rate"] *= 100
    a, b = st.columns(2)
    with a:
        fig = px.line(lead, x="booking_lead_bucket", y="no_show_rate", markers=True, title="Impact of Booking Lead Time on No-Show Rate", labels={"booking_lead_bucket":"Booking lead time", "no_show_rate":"No-show rate (%)"}, color_discrete_sequence=[CORAL])
        chart(fig, ref=overall)
    with b:
        stretch(st.dataframe, lead.round(2), hide_index=True)
    section("Time, day, appointment type and booking channel")
    ns["day_type"] = np.where(ns["appointment_date"].dt.dayofweek >= 5, "Weekend", "Weekday")
    a, b = st.columns(2)
    with a:
        rate_bar(notebook_rate(ns, "time_of_day"), "time_of_day", "No-Show Rate by Time of Day")
    with b:
        rate_bar(notebook_rate(ns, "day_type"), "day_type", "No-Show Rate: Weekday vs Weekend")
    a, b = st.columns(2)
    with a:
        rate_bar(notebook_rate(ns, "appointment_type"), "appointment_type", "No-Show Rate by Appointment Type")
    with b:
        rate_bar(notebook_rate(ns, "booking_channel"), "booking_channel", "No-Show Rate by Booking Channel")

elif page == "Reminders & Engagement":
    header("Reminder & Engagement Effectiveness", "Reminder reduction, prior no-show history and attendance by membership and visit type.")
    ns = f[f["appointment_status"].ne("Scheduled")].copy()
    def engagement_rate(data, col):
        out = data.groupby(col, dropna=False)["no_show_flag"].agg(appointments="count", no_shows="sum", no_show_rate="mean").reset_index()
        out["no_show_rate"] *= 100
        return out
    section("Reminder type effectiveness")
    reminder = engagement_rate(ns, "reminder_type").sort_values("no_show_rate", ascending=False)
    baseline_rows = reminder[reminder["reminder_type"].eq("No Reminder")]
    baseline = float(baseline_rows["no_show_rate"].iloc[0]) if len(baseline_rows) else np.nan
    reminder["reduction_pct"] = ((baseline - reminder["no_show_rate"]) / baseline * 100) if pd.notna(baseline) and baseline else np.nan
    a, b = st.columns(2)
    with a:
        chart(px.bar(reminder, x="reminder_type", y="no_show_rate", title="No-Show Rate by Reminder Type", labels={"reminder_type":"Reminder type", "no_show_rate":"No-show rate (%)"}, color_discrete_sequence=[CORAL]))
    with b:
        rem_long = reminder.melt(id_vars="reminder_type", value_vars=["no_show_rate", "reduction_pct"], var_name="Metric", value_name="Percentage")
        chart(px.bar(rem_long, x="reminder_type", y="Percentage", color="Metric", barmode="group", title="No-Show Rate vs Reduction from No-Reminder Baseline", labels={"reminder_type":"Reminder type"}))
    stretch(st.dataframe, reminder.round(2), hide_index=True)
    section("Previous no-show history")
    ns["prior_no_show_group"] = pd.cut(ns["patient_prior_no_shows"], bins=[-1, 0, 1, 2, np.inf], labels=["0", "1", "2", "3+"])
    prior = engagement_rate(ns, "prior_no_show_group")
    prior["prior_no_show_group"] = prior["prior_no_show_group"].astype(str)
    prior["prior_no_show_group"] = pd.Categorical(prior["prior_no_show_group"], ["0", "1", "2", "3+"], ordered=True)
    prior = prior.sort_values("prior_no_show_group")
    chart(px.bar(prior, x="prior_no_show_group", y="no_show_rate", title="No-Show Rate by Previous No-Show Count", labels={"prior_no_show_group":"Previous no-show count", "no_show_rate":"Current no-show rate (%)"}, color_discrete_sequence=[CORAL]))
    section("Attendance by membership type and first-visit flag")
    a, b = st.columns(2)
    with a:
        member = ns.groupby("membership_type")["appointment_status"].agg(total_appointments="count", completed=lambda x:(x=="Completed").sum(), attendance_rate=lambda x:(x=="Completed").mean()*100).reset_index().sort_values("attendance_rate", ascending=False)
        chart(px.bar(member, x="membership_type", y="attendance_rate", title="Attendance Rate by Membership Type", labels={"membership_type":"Membership type", "attendance_rate":"Attendance rate (%)"}, color_discrete_sequence=[TEAL]))
        stretch(st.dataframe, member.round(2), hide_index=True)
    with b:
        visit = ns.groupby("is_first_visit")["appointment_status"].agg(total_appointments="count", completed=lambda x:(x=="Completed").sum(), attendance_rate=lambda x:(x=="Completed").mean()*100).reset_index()
        visit["Patient Type"] = visit["is_first_visit"].map({0:"Repeat Patients", 1:"First-Time Patients"}).fillna(visit["is_first_visit"].astype(str))
        chart(px.bar(visit, x="Patient Type", y="attendance_rate", title="Attendance Rate: First-Time vs Repeat Patients", labels={"attendance_rate":"Attendance rate (%)"}, color_discrete_sequence=[BLUE]))
        stretch(st.dataframe, visit.drop(columns=["is_first_visit"]).round(2), hide_index=True)
        if (visit["is_first_visit"].eq(1) & visit["completed"].gt(0)).sum() == 0:
            st.warning("Notebook data limitation: no is_first_visit = 1 appointment is Completed. Do not conclude that repeat patients attend more reliably from this column.")

elif page == "Patient Segmentation":
    header("Patient & Demographic Segmentation", "Age, gender, chronic conditions, visit reasons and specialty-specific age distributions.")
    ns = f[f["appointment_status"].ne("Scheduled")].copy()
    def demographic_rate(col):
        out = ns.groupby(col, dropna=False)["no_show_flag"].agg(total_appointments="count", no_shows="sum", no_show_rate="mean").reset_index()
        out["no_show_rate"] *= 100
        return out
    kpi_strip([
        ("Average patient age", f'{f["patient_age"].mean():.2f} years'),
        ("Gender categories", fmt_num(f["patient_gender"].nunique())),
        ("Age groups", fmt_num(f["age_group"].nunique())),
        ("Visit reasons", fmt_num(f["visit_reason"].nunique())),
    ])
    section("No-show rate by age group, gender and chronic condition")
    age_order = ["Child (0-12)", "Teen (13-18)", "Young Adult (19-30)", "Adult (31-45)", "Middle-aged (46-60)", "Senior (60+)"]
    age = demographic_rate("age_group").set_index("age_group").reindex(age_order).dropna(subset=["no_show_rate"]).reset_index()
    a, b = st.columns(2)
    with a:
        rate_bar(age, "age_group", "No-Show Rate by Age Group")
    with b:
        gender = demographic_rate("patient_gender")
        rate_bar(gender, "patient_gender", "No-Show Rate by Gender")
    chronic = demographic_rate("patient_chronic_condition")
    rate_bar(chronic, "patient_chronic_condition", "No-Show Rate by Chronic Condition", horizontal=True)
    section("Visit reason volume and no-show rate")
    visit = ns.groupby("visit_reason")["no_show_flag"].agg(total_appointments="count", no_show_rate="mean").reset_index()
    visit["no_show_rate"] *= 100
    a, b = st.columns(2)
    with a:
        chart(px.bar(visit.sort_values("total_appointments"), x="total_appointments", y="visit_reason", orientation="h", title="Most Common Visit Reasons", labels={"total_appointments":"Total appointments", "visit_reason":"Visit reason"}, color_discrete_sequence=[BLUE]), height=max(360, 28*len(visit)+120))
    with b:
        chart(px.bar(visit.sort_values("no_show_rate"), x="no_show_rate", y="visit_reason", orientation="h", title="No-Show Rate by Visit Reason", labels={"no_show_rate":"No-show rate (%)", "visit_reason":"Visit reason"}, color_discrete_sequence=[CORAL]), height=max(360, 28*len(visit)+120))
    stretch(st.dataframe, visit.sort_values("total_appointments", ascending=False).round(2), hide_index=True)
    section("Completed patient age distribution: Paediatrics, Gynaecology and Psychiatry")
    specialty_subset = c[c["specialty"].isin(["Paediatrics", "Gynaecology", "Psychiatry"])].copy()
    if not specialty_subset.empty:
        specialty_age = specialty_subset.groupby("specialty")["patient_age"].agg(total_patients="count", average_age="mean", min_age="min", max_age="max").round(2).reset_index()
        stretch(st.dataframe, specialty_age, hide_index=True)
        for specialty_name in ["Paediatrics", "Gynaecology", "Psychiatry"]:
            data = specialty_subset[specialty_subset["specialty"].eq(specialty_name)]
            if not data.empty:
                start, end, bin_size = (1, 19, 1) if specialty_name == "Paediatrics" else (0, 90, 5)
                fig = px.histogram(data, x="patient_age", title=f"Patient Age — {specialty_name}", labels={"patient_age":"Patient age (years)"}, color_discrete_sequence=[BLUE if specialty_name=="Paediatrics" else TEAL if specialty_name=="Gynaecology" else PINK])
                fig.update_traces(xbins=dict(start=start, end=end, size=bin_size))
                fig.update_xaxes(range=[start,end], dtick=bin_size)
                chart(fig, height=300, legend=False)
        st.info("Notebook observation: Paediatrics patients are 1–18 years; Gynaecology and Psychiatry include ages 1–85. Check data quality for unusually young ages in these specialties.")
    else:
        st.info("No Completed appointments for these specialties under the current filters.")

elif page == "Financial Performance":
    header("Financial Performance", "Potential no-show fee loss and gross fees charged for completed appointments.")
    comp = c
    no = f[f["appointment_status"].eq("No-Show")]
    # Notebook formula: each no-show's standard consultation fee after discount.
    lost = (no["consultation_fee"] * (1 - no["discount_pct"] / 100)).sum()
    actual_total = comp["actual_fee_charged"].sum()
    realized_total = comp["revenue_realized"].sum() if "revenue_realized" in comp else np.nan
    kpi_strip([
        ("Estimated lost revenue", fmt_money(lost), "No-show fee after discount; estimate", "risk"),
        ("Completed gross fees", fmt_money(actual_total), "Sum of actual_fee_charged", "good"),
        ("Realised revenue", fmt_money(realized_total) if pd.notna(realized_total) else "—", "Comparison only"),
        ("Completed appointments", fmt_num(len(comp))),
    ])
    st.caption("Notebook definition: gross revenue analysis uses actual_fee_charged, not patient_out_of_pocket or revenue_realized. Lost revenue is an estimate based on consultation_fee after discount.")
    section("Average revenue by specialty and appointment type")
    specialty_rev = comp.groupby("specialty")["actual_fee_charged"].agg(total_appointments="count", average_revenue="mean").reset_index().sort_values("average_revenue", ascending=False)
    appointment_rev = comp.groupby("appointment_type")["actual_fee_charged"].agg(total_appointments="count", average_revenue="mean").reset_index().sort_values("average_revenue", ascending=False)
    a, b = st.columns(2)
    with a:
        chart(px.bar(specialty_rev, x="average_revenue", y="specialty", orientation="h", title="Average Revenue by Specialty", labels={"average_revenue":"Average revenue (₹)", "specialty":"Specialty"}, color_discrete_sequence=[TEAL]), height=max(360, 28*len(specialty_rev)+120))
        stretch(st.dataframe, specialty_rev.round(2), hide_index=True)
    with b:
        chart(px.bar(appointment_rev, x="appointment_type", y="average_revenue", title="Average Revenue by Appointment Type", labels={"appointment_type":"Appointment type", "average_revenue":"Average revenue (₹)"}, color_discrete_sequence=[TEAL]))
        stretch(st.dataframe, appointment_rev.round(2), hide_index=True)
    section("City-wise gross revenue and payment mode mix")
    city_rev = comp.groupby("city")["actual_fee_charged"].agg(total_appointments="count", total_revenue="sum").reset_index().sort_values("total_revenue", ascending=False)
    payment = comp.groupby("payment_mode")["patient_id"].agg(total_appointments="count").reset_index().sort_values("total_appointments", ascending=False)
    payment["percentage_shared"] = payment["total_appointments"] / payment["total_appointments"].sum() * 100 if len(payment) else 0
    a, b = st.columns(2)
    with a:
        chart(px.bar(city_rev, x="total_revenue", y="city", orientation="h", title="Total Revenue by City", labels={"total_revenue":"Total revenue (₹)", "city":"City"}, color_discrete_sequence=[TEAL]), height=max(360, 28*len(city_rev)+120))
        stretch(st.dataframe, city_rev.round(2), hide_index=True)
    with b:
        chart(px.pie(payment, names="payment_mode", values="total_appointments", hole=.58, title="Payment Mode Distribution"), center=(fmt_num(len(comp)), "completed visits"))
        stretch(st.dataframe, payment.round(2), hide_index=True)
    section("Insurance coverage and out-of-pocket payment")
    insurance = comp.groupby("insurance_coverage")["patient_out_of_pocket"].agg(completed_appointments="count", Average_patient_out_of_pocket="mean").reset_index().round(2)
    chart(px.bar(insurance, x="insurance_coverage", y="Average_patient_out_of_pocket", title="Average Out-of-Pocket Payment by Insurance Coverage", labels={"insurance_coverage":"Insurance coverage", "Average_patient_out_of_pocket":"Average patient payment (₹)"}, color_discrete_sequence=[AMBER]))
    stretch(st.dataframe, insurance, hide_index=True)

elif page == "Doctor & Service Quality":
    header("Doctor Utilisation & Service Quality", "Completed-appointment utilisation, waiting time, satisfaction and doctor fees.")
    comp = c
    kpi_strip([
        ("Completed appointments", fmt_num(len(comp))),
        ("Avg patient satisfaction", f'{comp["patient_satisfaction_score"].mean():.2f}' if len(comp) else "—"),
        ("Avg wait time", f'{comp["wait_time_minutes"].mean():.2f} min' if len(comp) else "—", "Completed only"),
        ("Avg utilisation", f'{comp["doctor_utilization_pct"].mean():.2f}%' if len(comp) else "—", "Completed only"),
    ])
    if len(comp):
        section("Doctor utilisation by specialty")
        util = comp.groupby("specialty")["doctor_utilization_pct"].agg(completed_appointments="count", average_utilization="mean").reset_index().sort_values("average_utilization", ascending=False)
        chart(px.bar(util, x="average_utilization", y="specialty", orientation="h", title="Doctor Utilisation Rate Across Specialties", labels={"average_utilization":"Average doctor utilisation (%)", "specialty":"Specialty"}, color_discrete_sequence=[TEAL]), height=max(360, 28*len(util)+120))
        stretch(st.dataframe, util.round(2), hide_index=True)
        section("Waiting time distribution and variation")
        a, b = st.columns(2)
        with a:
            wait = comp[["wait_time_minutes"]].dropna()
            chart(px.histogram(wait, x="wait_time_minutes", nbins=30, title="Distribution of Waiting Time", labels={"wait_time_minutes":"Waiting time (minutes)"}, color_discrete_sequence=[AMBER]))
        with b:
            wait_spec = comp.groupby("specialty")["wait_time_minutes"].agg(completed_appointments="count", average_wait_time="mean").reset_index().sort_values("average_wait_time", ascending=False)
            chart(px.bar(wait_spec, x="average_wait_time", y="specialty", orientation="h", title="Average Waiting Time by Specialty", labels={"average_wait_time":"Average wait (minutes)", "specialty":"Specialty"}, color_discrete_sequence=[AMBER]), height=max(360, 28*len(wait_spec)+120))
        tod_wait = comp.groupby("time_of_day")["wait_time_minutes"].agg(completed_appointments="count", average_wait_time="mean").reset_index().sort_values("average_wait_time", ascending=False)
        chart(px.bar(tod_wait, x="time_of_day", y="average_wait_time", title="Average Waiting Time by Time of Day", labels={"time_of_day":"Time of day", "average_wait_time":"Average wait (minutes)"}, color_discrete_sequence=[AMBER]))
        section("Consultation duration vs patient satisfaction")
        corr = comp["consultation_duration_min"].corr(comp["patient_satisfaction_score"])
        st.metric("Correlation", f"{corr:.3f}" if pd.notna(corr) else "—")
        a, b = st.columns(2)
        with a:
            chart(px.scatter(comp, x="consultation_duration_min", y="patient_satisfaction_score", opacity=.4, title="Consultation Duration vs Patient Satisfaction", labels={"consultation_duration_min":"Consultation duration (minutes)", "patient_satisfaction_score":"Patient satisfaction score"}))
        with b:
            comp["duration_bucket"] = pd.cut(comp["consultation_duration_min"], bins=[0,10,20,30,60], labels=["0-10", "11-20", "21-30", "31+"])
            dur_sat = comp.groupby("duration_bucket", observed=False)["patient_satisfaction_score"].mean().reset_index(name="average_satisfaction")
            chart(px.bar(dur_sat, x="duration_bucket", y="average_satisfaction", title="Average Satisfaction by Duration Bucket", labels={"duration_bucket":"Consultation duration (minutes)", "average_satisfaction":"Average satisfaction score"}, color_discrete_sequence=[BLUE]))
        section("Doctor experience vs standard and actual fees")
        doc = doctors.copy()
        doc["experience_band"] = pd.cut(doc["experience_years"], bins=[-1,5,10,20,100], labels=["0-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"])
        std_corr = doc["experience_years"].corr(doc["consultation_fee"])
        actual_corr = comp["doctor_experience_years"].corr(comp["actual_fee_charged"]) if "doctor_experience_years" in comp else np.nan
        a, b = st.columns(2)
        with a:
            st.metric("Experience vs standard fee correlation", f"{std_corr:.3f}" if pd.notna(std_corr) else "—")
            chart(px.scatter(doc, x="experience_years", y="consultation_fee", opacity=.6, title="Doctor Experience vs Standard Fee", labels={"experience_years":"Experience (years)", "consultation_fee":"Standard fee (₹)"}, color_discrete_sequence=[BLUE]))
            band = doc.groupby("experience_band", observed=True)["consultation_fee"].mean().reset_index(name="average_fee")
            chart(px.bar(band, x="experience_band", y="average_fee", title="Average Standard Fee by Experience Band", labels={"experience_band":"Experience", "average_fee":"Average fee (₹)"}, color_discrete_sequence=[TEAL]))
        with b:
            st.metric("Experience vs actual fee charged correlation", f"{actual_corr:.3f}" if pd.notna(actual_corr) else "—")
            actual = comp.groupby(["doctor_id", "doctor_experience_years"], as_index=False).agg(actual_fee_charged=("actual_fee_charged", "mean"), appointments=("appointment_id", "count"))
            chart(px.scatter(actual, x="doctor_experience_years", y="actual_fee_charged", size="appointments", hover_name="doctor_id", title="Doctor Experience vs Actual Fee Charged", labels={"doctor_experience_years":"Experience (years)", "actual_fee_charged":"Actual fee charged (₹)"}, color="doctor_experience_years", color_continuous_scale=BLUE_SCALE))
    else:
        st.info("No Completed appointments match the current filters.")

