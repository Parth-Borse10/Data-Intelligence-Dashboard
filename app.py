import html

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Data Intelligence Dashboard", page_icon="📊", layout="wide")

COLORS = ["#0F9D8A", "#FF7A59", "#3B82F6", "#F5B700", "#E85D9E", "#7BC950"]

st.markdown("""
<style>
.stApp {background:#F7FAF9;}
.stApp::before, .stApp::after {content:""; position:fixed; width:46vw; height:46vw; border-radius:50%; filter:blur(90px);
  opacity:.28; pointer-events:none; animation:drift 14s ease-in-out infinite alternate;}
.stApp::before {background:#8EF0D2; top:-18vw; right:-10vw;}
.stApp::after {background:#FFD0B5; bottom:-22vw; left:-8vw; animation-delay:-7s;}
@keyframes drift {to {transform:translate(-8vw,7vh) scale(1.15);}}
@keyframes rise {from {opacity:0; transform:translateY(22px);} to {opacity:1; transform:none;}}
.hero {animation:rise .7s cubic-bezier(.2,.8,.2,1); padding:8px 0 4px;}
.hero h1 {font-size:2.9rem; line-height:1.1; letter-spacing:-.03em; padding:0; margin:0; color:#12263A;}
.hero h1 span {background:linear-gradient(90deg,#0F9D8A,#3B82F6,#FF7A59,#0F9D8A); background-size:300% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:shine 7s linear infinite;}
@keyframes shine {to {background-position:300% 0;}}
.hero p {color:#557; font-size:1.05rem; margin:8px 0 0;}
.card {background:#fff; border:1px solid #E3ECEA; border-radius:22px; padding:18px 20px; margin-bottom:12px; min-height:108px;
  box-shadow:0 8px 24px rgba(18,38,58,.06); animation:rise .6s ease-out both; transition:transform .3s cubic-bezier(.3,1.6,.5,1), box-shadow .3s;}
.card:hover {transform:translateY(-6px) scale(1.02); box-shadow:0 18px 36px rgba(15,157,138,.18);}
.label {color:#6B7C8F; font-size:.82rem; font-weight:600;}
.value {color:#12263A; font-size:1.7rem; font-weight:800; overflow-wrap:anywhere;}
.note {color:#7D8C9C; font-size:.8rem;}
[data-testid="stPlotlyChart"] {background:#fff; border:1px solid #E3ECEA; border-radius:22px; padding:8px; box-shadow:0 8px 24px rgba(18,38,58,.05); animation:rise .6s ease-out;}
.stButton button, .stDownloadButton button {border-radius:999px; transition:transform .2s;}
.stButton button:hover, .stDownloadButton button:hover {transform:translateY(-3px);}
@media (prefers-reduced-motion: reduce) {*, *::before, *::after {animation:none !important; transition:none !important;}}
</style>
""", unsafe_allow_html=True)


def card(column, label, value, note=""):
    column.markdown(
        f'<div class="card"><div class="label">{html.escape(str(label))}</div>'
        f'<div class="value">{html.escape(str(value))}</div>'
        f'<div class="note">{html.escape(str(note))}</div></div>',
        unsafe_allow_html=True,
    )


def show(fig, height=380, **kwargs):
    fig.update_layout(
        template="plotly_white", height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=16, r=16, t=56, b=12),
        transition_duration=500,
    )
    return st.plotly_chart(fig, width="stretch", theme=None, **kwargs)


def counters(items):
    boxes = "".join(
        f'<div class="k" style="--c:{color};animation-delay:{i * .1}s"><small>{label}</small>'
        f'<b data-to="{value}" data-d="{digits}" data-s="{suffix}">0</b></div>'
        for i, (label, value, digits, suffix, color) in enumerate(items))
    st.iframe("""<style>body{margin:0;font-family:system-ui,sans-serif}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;padding:8px 2px}
.k{border-radius:22px;padding:18px 20px;color:#fff;background:var(--c);animation:in .6s ease-out both;transition:transform .3s}.k:hover{transform:translateY(-6px) rotate(-1deg)}
small{display:block;font-weight:600;opacity:.92}b{font-size:2rem}@keyframes in{from{opacity:0;transform:translateY(18px)}}</style><div class="g">""" + boxes + """</div>
<script>document.querySelectorAll('b').forEach(e=>{const to=+e.dataset.to,d=+e.dataset.d,t0=performance.now();
(function step(t){const p=Math.min((t-t0)/1100,1);e.textContent=(to*(1-Math.pow(1-p,3))).toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d})+e.dataset.s;
if(p<1)requestAnimationFrame(step)})(t0)})</script>""", height=150)


@st.cache_data
def sample_data():
    rng = np.random.default_rng(7)
    n = 500
    df = pd.DataFrame({
        "order_date": pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 330, n), unit="D"),
        "region": rng.choice(["North", "South", "East", "West"], n),
        "category": rng.choice(["Electronics", "Furniture", "Grocery", "Clothing"], n),
        "units": rng.integers(1, 12, n),
        "sales": rng.normal(5000, 1200, n).round(2),
    })
    price = df["category"].map({"Electronics": 1500, "Furniture": 1100, "Grocery": 350, "Clothing": 650})
    season = 1 + df["order_date"].dt.month / 20
    df["sales"] = (df["units"] * price * season * rng.normal(1, .12, n)).round(2)
    df.loc[rng.choice(n, 8, replace=False), "sales"] *= 3
    df.loc[rng.choice(n, 15, replace=False), "region"] = None
    return df


@st.cache_data
def read_csv(file):
    try:
        return pd.read_csv(file)
    except UnicodeDecodeError:
        file.seek(0)
        return pd.read_csv(file, encoding="latin-1")


def parse_dates(df):
    for col in df.select_dtypes(include=["object", "string"]).columns:
        if "date" in str(col).lower():
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            if parsed.notna().mean() > 0.9:
                df[col] = parsed
    return df


st.markdown(
    '<div class="hero"><h1>Meet your data.<br><span>Data Intelligence Dashboard</span></h1>'
    "<p>Drop in a CSV, click the charts and find what stands out.</p></div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("📂 Data")
    uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
    use_sample = st.toggle("Use sample sales data", value=uploaded is None, disabled=uploaded is not None)

if uploaded is not None:
    try:
        raw = read_csv(uploaded)
    except (pd.errors.ParserError, pd.errors.EmptyDataError):
        st.error("This file could not be read. Please upload a valid CSV.")
        st.stop()
elif use_sample:
    raw = sample_data()
    st.caption("Showing made-up sample data. Upload your own CSV from the sidebar.")
else:
    st.info("Upload a CSV or switch on the sample data in the sidebar.")
    st.stop()

if raw.empty:
    st.error("The file has no data rows.")
    st.stop()

raw = parse_dates(raw.copy())

with st.sidebar:
    st.header("🧹 Cleaning")
    drop_dupes = st.toggle("Remove duplicate rows", value=True)
    fill = st.selectbox("Missing values", ["Keep as is", "Fill (median / most common)", "Drop rows"])

df = raw.drop_duplicates() if drop_dupes else raw.copy()
if fill == "Drop rows":
    df = df.dropna()
elif fill.startswith("Fill"):
    for col in df.columns:
        if df[col].notna().any():
            if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[col].mode().iloc[0])

with st.sidebar:
    st.header("🔍 Filters")
    for col in df.select_dtypes(include=["object", "string"]).columns:
        options = sorted(df[col].dropna().unique(), key=str)
        if 1 < len(options) <= 50:
            if len(options) <= 8:
                chosen = st.pills(str(col), options, selection_mode="multi")
            else:
                chosen = st.multiselect(str(col), options, placeholder="All")
            if chosen:
                df = df[df[col].isin(chosen)]

if df.empty:
    st.warning("No rows match these settings. Remove a filter or change the cleaning option.")
    st.stop()

numeric = list(df.select_dtypes(include="number").columns)
categorical = list(df.select_dtypes(include=["object", "string", "category", "bool"]).columns)
dates = list(df.select_dtypes(include="datetime").columns)

# Clicking a bar filters the whole dashboard
groupable = [c for c in categorical if 1 < df[c].nunique() <= 30]
round_no = st.session_state.setdefault("round", 0)
picked = None
if groupable:
    group = st.session_state.get("group", groupable[0])
    group = group if group in groupable else groupable[0]
    chart_key = f"bars-{group}-{round_no}"
    points = st.session_state.get(chart_key, {}).get("selection", {}).get("points", [])
    if points:
        picked = points[0]["x"]
full = df
if picked is not None:
    match = full[group].astype(str) == str(picked)
    if match.any():
        df = full[match]
    else:
        picked = None

missing = int(raw.isna().sum().sum())
duplicates = int(raw.duplicated().sum())
health = max(0.0, 100 * (1 - missing / raw.size) - 100 * duplicates / len(raw))

items = [("Rows in view", len(df), 0, "", "linear-gradient(135deg,#0F9D8A,#35C6A8)"),
         ("Data health score", round(health, 1), 1, "%", "linear-gradient(135deg,#3B82F6,#63B3F8)")]
if numeric:
    main = numeric[-1]
    safe = html.escape(str(main))
    items.append((f"Total {safe}", float(np.nan_to_num(df[main].sum())), 0, "", "linear-gradient(135deg,#FF7A59,#FFA270)"))
    items.append((f"Average {safe}", float(np.nan_to_num(df[main].mean())), 1, "", "linear-gradient(135deg,#E85D9E,#F48FBF)"))
counters(items)

if picked is not None:
    left, right = st.columns([4, 1])
    left.success(f"Showing only {group} = {picked}")
    if right.button("✖ Clear selection", width="stretch"):
        st.session_state["round"] += 1
        st.rerun()

page = st.segmented_control("View", ["✨ Overview", "🎨 Chart studio", "🚨 Anomalies", "🗂️ Data"],
                            default="✨ Overview", label_visibility="collapsed") or "✨ Overview"

if page == "✨ Overview":
    left, right = st.columns(2)
    with left:
        if groupable:
            st.selectbox("Group by (click a bar to filter)", groupable, key="group")
            if numeric:
                totals = full.groupby(group, as_index=False)[numeric[-1]].sum()
                value = numeric[-1]
            else:
                totals = full[group].value_counts().rename_axis(group).reset_index(name="rows")
                value = "rows"
            totals[group] = totals[group].astype(str)
            fig = px.bar(totals.sort_values(value, ascending=False), x=group, y=value, color=group,
                         title=f"{value} by {group}", color_discrete_sequence=COLORS)
            fig.update_layout(showlegend=False, clickmode="event+select")
            show(fig, key=chart_key, on_select="rerun", selection_mode="points")
        else:
            st.info("No category column to group by.")
    with right:
        if numeric:
            value = st.selectbox("Trend of", numeric, index=len(numeric) - 1)
            if dates:
                trend = df.dropna(subset=[dates[0]]).set_index(dates[0])[value].resample("MS").sum(min_count=1).reset_index()
                show(px.area(trend, x=dates[0], y=value, title=f"Monthly {value}", markers=True,
                             line_shape="spline", color_discrete_sequence=COLORS))
            else:
                show(px.histogram(df, x=value, title=f"Spread of {value}", color_discrete_sequence=COLORS))

    if dates and numeric and groupable:
        st.subheader("▶️ Watch it grow")
        value = numeric[-1]
        timed = df.dropna(subset=[dates[0], group])
        if len(timed):
            table = timed.pivot_table(index=timed[dates[0]].dt.to_period("M"), columns=group, values=value,
                                      aggfunc="sum").fillna(0).sort_index().cumsum()
            race = table.stack().rename("total").reset_index()
            race.columns = ["month", group, "total"]
            race["month"] = race["month"].astype(str)
            race[group] = race[group].astype(str)
            fig = px.bar(race, x="total", y=group, color=group, orientation="h", animation_frame="month",
                         range_x=[min(0, race["total"].min()), max(1, race["total"].max() * 1.1)],
                         title=f"Running total of {value}. Press play.", color_discrete_sequence=COLORS)
            fig.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
            show(fig, 440)

elif page == "🎨 Chart studio":
    st.caption("Pick a chart and columns to build your own view.")
    kinds = ["Scatter", "Box", "Histogram", "Treemap", "3D scatter"]
    kind = st.pills("Chart type", kinds, default="Scatter") or "Scatter"
    if not numeric:
        st.info("The chart studio needs a numeric column.")
    else:
        a, b, c = st.columns(3)
        x = a.selectbox("X", numeric + categorical)
        y = b.selectbox("Value", numeric, index=len(numeric) - 1)
        colour = c.selectbox("Colour by", ["None"] + groupable)
        colour = None if colour == "None" else colour
        common = dict(color=colour, color_discrete_sequence=COLORS)
        if kind == "Scatter":
            show(px.scatter(df, x=x, y=y, opacity=.75, **common), 520)
        elif kind == "Box":
            show(px.box(df, x=colour, y=y, **common), 520)
        elif kind == "Histogram":
            show(px.histogram(df, x=x, nbins=40, **common), 520)
        elif kind == "Treemap":
            path = [c for c in dict.fromkeys([colour, x if x in groupable else None]) if c] or groupable[:1]
            tree = df.dropna(subset=path) if path else df
            if path and len(tree) and (tree[y].dropna() >= 0).all() and tree[y].sum() > 0:
                show(px.treemap(tree.fillna({y: 0}), path=path, values=y, color_discrete_sequence=COLORS), 520)
            else:
                st.info("A treemap needs a category column and positive values.")
        elif len(numeric) >= 3:
            z = st.selectbox("Third number", [n for n in numeric if n != y])
            x3 = next(n for n in numeric if n not in (y, z))
            show(px.scatter_3d(df, x=x3, y=z, z=y, opacity=.75, **common), 600)
        else:
            st.info("3D scatter needs at least three numeric columns.")

elif page == "🚨 Anomalies":
    if not numeric:
        st.info("Anomaly detection needs a numeric column.")
    else:
        a, b = st.columns(2)
        col = a.selectbox("Check column", numeric, index=len(numeric) - 1)
        method = b.pills("Method", ["Standard deviation", "IQR"], default="Standard deviation") or "Standard deviation"
        if method == "IQR":
            limit = st.slider("Sensitivity (times the IQR)", 0.5, 3.0, 1.5, 0.1)
            q1, q3 = df[col].quantile([.25, .75])
            low, high = q1 - limit * (q3 - q1), q3 + limit * (q3 - q1)
        else:
            limit = st.slider("Sensitivity (standard deviations)", 1.0, 4.0, 2.0, 0.1)
            low, high = df[col].mean() - limit * df[col].std(), df[col].mean() + limit * df[col].std()
        flag = ((df[col] < low) | (df[col] > high)).fillna(False).astype(bool)
        a, b, c = st.columns(3)
        card(a, "Flagged rows", f"{int(flag.sum()):,}", f"{100 * flag.mean():.1f}% of view")
        card(b, "Lower limit", f"{low:,.2f}")
        card(c, "Upper limit", f"{high:,.2f}")
        position = np.arange(1, len(df) + 1)
        fig = go.Figure()
        for name, mask, colour, size in [("Normal", ~flag, "#0F9D8A", 7), ("Unusual", flag, "#FF5A36", 13)]:
            fig.add_scatter(x=position[mask.to_numpy()], y=df.loc[mask, col], mode="markers", name=name,
                            marker=dict(color=colour, size=size, line=dict(color="white", width=1)))
        if pd.notna(low) and pd.notna(high):
            fig.add_hrect(y0=low, y1=high, fillcolor="#0F9D8A", opacity=.08, line_width=0)
        fig.update_layout(title=f"Unusual values in {col} (shaded = normal range)", xaxis_title="Row number")
        show(fig, 440)
        st.dataframe(df[flag], width="stretch", hide_index=True)
        st.download_button("⬇️ Download flagged rows", df[flag].to_csv(index=False), "anomalies.csv", "text/csv")

else:
    quality = pd.DataFrame({
        "column": raw.columns.astype(str),
        "type": raw.dtypes.astype(str).values,
        "missing": raw.isna().sum().values,
        "unique": raw.nunique().values,
    })
    st.subheader("Column quality (uploaded file)")
    st.dataframe(quality, width="stretch", hide_index=True)
    st.subheader("Cleaned and filtered data")
    st.dataframe(df, width="stretch", hide_index=True)
    st.download_button("⬇️ Download this data", df.to_csv(index=False), "cleaned_data.csv", "text/csv")
