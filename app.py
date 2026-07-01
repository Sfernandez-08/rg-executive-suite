
from pathlib import Path
from datetime import datetime
import io
import re
import unicodedata

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# RG EXECUTIVE SUITE v6.0
# ============================================================

st.set_page_config(
    page_title="RG Executive Suite v6.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Corporate palette
RG_YELLOW = "#FFD400"
RG_DARK_BLUE = "#002B6C"
RG_BLUE = "#0057B8"
RG_RED = "#E31B23"
RG_LIGHT = "#F8FBFF"
RG_GREEN = "#20A464"
RG_ORANGE = "#FF9F1C"
RG_DARK = "#1F2430"
RG_GRAY = "#6B7280"


# ============================================================
# STYLE
# ============================================================

st.markdown(
    """
<style>
.stApp {
    background: linear-gradient(180deg,#F8FBFF 0%,#EEF4FB 100%);
}

[data-testid="stSidebar"] {
    background: #002B6C;
}

[data-testid="stSidebar"] * {
    color: #F8FBFF;
}

.block-container {
    padding-top: 1.1rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(135deg,#002B6C 0%,#0057B8 62%,#FFD400 100%);
    padding: 26px 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(0,43,108,.18);
}

.hero h1 {
    font-size: 42px;
    line-height: .95;
    margin: 0;
    letter-spacing: -1.8px;
}

.hero p {
    font-size: 15px;
    margin: 10px 0 0 0;
    opacity: .92;
    max-width: 1050px;
}

.badge {
    display: inline-block;
    background: rgba(255,255,255,.16);
    padding: 6px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .8px;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #DDE6F2;
    padding: 16px;
    border-radius: 16px;
    min-height: 115px;
    box-shadow: 0 8px 22px rgba(31,36,48,.06);
}

.metric-card.dark { background:#002B6C; color:white; }
.metric-card.blue { background:#0057B8; color:white; }
.metric-card.red { background:#E31B23; color:white; }
.metric-card.yellow { background:#FFD400; color:#002B6C; }
.metric-card.green { background:#E6F4EC; color:#153D2B; }
.metric-card.orange { background:#FFF1DB; color:#4A2A00; }

.metric-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6B7280;
    font-weight: 900;
}

.metric-card.dark .metric-label,
.metric-card.blue .metric-label,
.metric-card.red .metric-label {
    color: rgba(255,255,255,.72);
}

.metric-value {
    font-size: 25px;
    font-weight: 950;
    letter-spacing: -1px;
    margin-top: 8px;
    white-space: nowrap;
}

.metric-note {
    font-size: 12px;
    color: #6B7280;
    margin-top: 6px;
}

.metric-card.dark .metric-note,
.metric-card.blue .metric-note,
.metric-card.red .metric-note {
    color: rgba(255,255,255,.74);
}

.section-header {
    border-bottom: 1px solid #DDE6F2;
    padding-bottom: 8px;
    margin-top: 26px;
    margin-bottom: 16px;
}

.section-number {
    color: #E31B23;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 1px;
    margin-right: 10px;
}

.section-title {
    font-size: 24px;
    font-weight: 950;
    letter-spacing: -1px;
}

.insight {
    background: #FFF2CC;
    border-left: 5px solid #002B6C;
    padding: 14px 17px;
    margin-top: 14px;
    border-radius: 10px;
    font-weight: 650;
    color: #1F2430;
}

.login-card {
    max-width: 460px;
    margin: 7vh auto;
    background: white;
    padding: 30px;
    border-radius: 20px;
    box-shadow: 0 16px 40px rgba(0,43,108,.16);
    border: 1px solid #DDE6F2;
}

.small-muted {
    font-size: 12px;
    color: #6B7280;
}

div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# LOGIN
# ============================================================

USERS = {
    "stephanie": {"password": "RG2026", "name": "Stephanie", "role": "Administrador"},
    "supply": {"password": "Supply2026", "name": "Supply", "role": "Consulta"},
    "gerencia": {"password": "Gerencia2026", "name": "Gerencia", "role": "Ejecutivo"},
}


def login_screen():
    st.markdown('<div class="login-card">', unsafe_allow_html=True)
    logo = Path("rg_logo.png")
    if logo.exists():
        st.image(str(logo), width=150)
    st.markdown("## 🔐 RG Executive Suite")
    st.caption("Acceso privado · Repuestos Gigante")

    user = st.text_input("Usuario")
    password = st.text_input("Contraseña", type="password")

    if st.button("Ingresar", use_container_width=True):
        key = user.strip().lower()
        if key in USERS and USERS[key]["password"] == password:
            st.session_state["auth"] = True
            st.session_state["user"] = USERS[key]
            st.rerun()
        else:
            st.error("Usuario o contraseña incorrectos.")

    st.markdown(
        '<p class="small-muted">Usuario demo: <b>stephanie</b> · Contraseña: <b>RG2026</b></p>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


if "auth" not in st.session_state:
    st.session_state["auth"] = False

if not st.session_state["auth"]:
    login_screen()
    st.stop()


# ============================================================
# HELPERS
# ============================================================

def normalize_text(x):
    if pd.isna(x):
        return ""
    x = str(x).strip()
    x = "".join(c for c in unicodedata.normalize("NFKD", x) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", x)


def num(v):
    try:
        return "{:,.0f}".format(float(v)).replace(",", ".")
    except Exception:
        return "0"


def usd(v):
    try:
        return "${:,.2f}".format(float(v))
    except Exception:
        return "$0.00"


def pct(v):
    try:
        return "{:,.0f}%".format(float(v) * 100).replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "0%"


def usd2(v):
    try:
        return "${:,.2f}".format(float(v))
    except Exception:
        return "$0.00"


def is_money_col(col):
    return str(col).upper() in {
        "FOB", "MONTO_FOB", "MONTO US$ FOB",
        "COSTO_LOGISTICO", "TOTAL_ESTIMADO", "FLETE", "SEGURO", "INTERES"
    }


def style_table(df):
    fmt = {}
    center_cols = []
    for col in df.columns:
        if is_money_col(col):
            fmt[col] = "${:,.2f}"
            center_cols.append(col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            fmt[col] = "{:,.0f}"
            center_cols.append(col)

    styled = df.style.format(fmt)
    if center_cols:
        styled = styled.set_properties(subset=center_cols, **{"text-align": "center"})
    return styled


def metric_card(label, value, note="", style=""):
    st.markdown(
        f"""
    <div class="metric-card {style}">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def section(n, title):
    st.markdown(
        f"""
    <div class="section-header">
      <span class="section-number">{n}</span>
      <span class="section-title">{title}</span>
    </div>
    """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle, badge="RG Executive Analytics Suite"):
    st.markdown(
        f"""
    <div class="hero">
      <div class="badge">{badge}</div>
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


MODEL_PATTERNS = {
    "NANO200": r"NANO\s*200|NANO200",
    "NANO250": r"NANO\s*250(?:SS)?|NANO250",
    "LX200": r"LX\s*200|LX200",
    "LX250": r"LX\s*250|LX250",
    "X2": r"X2",
    "FOURMAX": r"FOURMAX",
    "CYCLONE": r"CYCLONE",
    "MAGNUM": r"MAGNUM",
    "TEKKEN": r"TEKKEN",
    "SF300": r"SF\s*300|SF300",
    "CITY125": r"CITY\s*125|CITY125",
    "GO150": r"GO\s*150|GO150",
    "RG50": r"RG\s*50|RG50",
}


def extract_model_units(text):
    """
    Extract units by model while avoiding duplicated cases such as:
    - 97 LX 200 - 2 MUESTRAS -> counts 97, not 99
    - 93 LX250 - 6 LX200 -> counts LX250=93 and LX200=6
    - NEW X2 - 104 -> counts X2=104
    - NEW LX200-1 -> counts LX200=1
    """
    t_original = normalize_text(text).upper()
    chunks = [c.strip() for c in t_original.split("/") if c.strip()]
    result = {m: 0 for m in MODEL_PATTERNS}

    for chunk in chunks:
        for model, alias in MODEL_PATTERNS.items():
            for mo in re.finditer(r"(\d{1,4})\s*[-]?\s*(?:NEW\s*)?(?:" + alias + r")", chunk):
                qty = int(mo.group(1))
                if qty < 2020:
                    result[model] += qty

            for mo in re.finditer(r"(?:NEW\s*)?(?:" + alias + r")\s*-\s*(\d{1,4})\b", chunk):
                prefix = chunk[: mo.start()]
                has_qty_before = re.search(r"\d{1,4}\s*[-]?\s*$", prefix) is not None
                if not has_qty_before:
                    qty = int(mo.group(1))
                    if qty < 2020:
                        result[model] += qty
    return result


def build_block(raw, sheet, tipo, bloque, mapping):
    rows = []
    for i in range(2, len(raw)):
        def get(k):
            idx = mapping.get(k)
            if idx is None or idx >= raw.shape[1]:
                return np.nan
            return raw.iat[i, idx]

        no = get("no")
        ship = get("shipper")
        cont = get("cont")
        prod = get("prod")
        monto = pd.to_numeric(get("monto"), errors="coerce")

        if pd.isna(no) and pd.isna(ship) and pd.isna(cont) and pd.isna(prod) and pd.isna(monto):
            continue

        # Container rows must have shipper + container/equipment.
        # This avoids auxiliary rows with invoice/mount but no real container.
        if normalize_text(ship) == "" or normalize_text(cont) == "":
            continue

        rows.append(
            {
                "Tipo": tipo,
                "Bloque": bloque,
                "No": no,
                "Shipper": normalize_text(get("shipper")),
                "Contenedor": normalize_text(get("cont")),
                "ETS": pd.to_datetime(get("ets"), errors="coerce"),
                "ETA": pd.to_datetime(get("eta"), errors="coerce"),
                "Factura": normalize_text(get("factura")),
                "Monto_FOB": pd.to_numeric(get("monto"), errors="coerce"),
                "Flete": pd.to_numeric(get("flete"), errors="coerce"),
                "Seguro": pd.to_numeric(get("seguro"), errors="coerce"),
                "Interes": pd.to_numeric(get("interes"), errors="coerce"),
                "Almacen_Fecha": pd.to_datetime(get("almacen"), errors="coerce"),
                "Agencia": normalize_text(get("agencia")),
                "Productos": normalize_text(get("prod")),
                "Docs": normalize_text(get("docs")),
                "Trans": normalize_text(get("trans")),
                "Hoja": sheet,
            }
        )

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    for c in ["Monto_FOB", "Flete", "Seguro", "Interes"]:
        out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0)

    if bloque == "Costa Rica":
        out["Estado"] = np.where(out["Almacen_Fecha"].notna(), "Almacén", "Puerto")
    else:
        out["Estado"] = "En agua"

    out["Costo_Logistico"] = out["Flete"] + out["Seguro"] + out["Interes"]
    out["Total_Estimado"] = out["Monto_FOB"] + out["Costo_Logistico"]

    out["Mes_ETA"] = out["ETA"].dt.to_period("M").astype(str).replace("NaT", "Sin ETA")
    out["Estado_Docs"] = np.select(
        [
            out["Docs"].str.contains("ü|✓|ok|listo", case=False, regex=True, na=False),
            out["Docs"].str.contains(r"\*", regex=True, na=False),
        ],
        ["Docs listos", "Pendiente / revisar"],
        default="Sin marcar",
    )

    today = pd.Timestamp.today().normalize()
    out["Dias_ETA"] = (out["ETA"] - today).dt.days
    out["Estado_ETA"] = np.select(
        [
            out["ETA"].isna(),
            out["Dias_ETA"] < 0,
            out["Dias_ETA"].between(0, 15, inclusive="both"),
            out["Dias_ETA"].between(16, 30, inclusive="both"),
        ],
        ["Sin ETA", "ETA vencida", "Próximos 15 días", "Próximos 30 días"],
        default="Mayor a 30 días",
    )

    if tipo == "Motocicletas":
        units = out["Productos"].apply(extract_model_units)
        for m in MODEL_PATTERNS:
            out[m] = units.apply(lambda d: d.get(m, 0))
        out["Unidades_Motos"] = out[list(MODEL_PATTERNS)].sum(axis=1)
    else:
        for m in MODEL_PATTERNS:
            out[m] = 0
        out["Unidades_Motos"] = 0

    return out


@st.cache_data(show_spinner=False)
def parse_workbook(uploaded_file=None):
    source = uploaded_file if uploaded_file is not None else "CONTROL_CONTENEDORES.xlsx"
    xls = pd.ExcelFile(source)
    frames = []

    for sheet in xls.sheet_names:
        raw = pd.read_excel(source, sheet_name=sheet, header=None)
        s = sheet.strip().upper()

        if "MOTO" in s:
            frames.append(
                build_block(
                    raw,
                    sheet,
                    "Motocicletas",
                    "Costa Rica",
                    {
                        "no": 0,
                        "shipper": 1,
                        "cont": 2,
                        "eta": 3,
                        "factura": 4,
                        "monto": 5,
                        "flete": 6,
                        "seguro": 7,
                        "interes": 8,
                        "almacen": 9,
                        "agencia": 10,
                        "prod": 11,
                        "docs": 15,
                    },
                )
            )
            frames.append(
                build_block(
                    raw,
                    sheet,
                    "Motocicletas",
                    "Tránsito",
                    {
                        "no": 16,
                        "shipper": 17,
                        "cont": 18,
                        "ets": 19,
                        "eta": 20,
                        "factura": 21,
                        "monto": 22,
                        "flete": 23,
                        "seguro": 24,
                        "interes": 25,
                        "agencia": 26,
                        "prod": 27,
                        "docs": 28,
                    },
                )
            )
        elif "REPUEST" in s:
            frames.append(
                build_block(
                    raw,
                    sheet,
                    "Repuestos",
                    "Costa Rica",
                    {
                        "no": 0,
                        "shipper": 1,
                        "cont": 2,
                        "eta": 3,
                        "factura": 4,
                        "monto": 5,
                        "flete": 6,
                        "seguro": 7,
                        "interes": 8,
                        "almacen": 9,
                        "agencia": 10,
                        "prod": 11,
                        "docs": 12,
                        "trans": 13,
                    },
                )
            )
            frames.append(
                build_block(
                    raw,
                    sheet,
                    "Repuestos",
                    "Tránsito",
                    {
                        "no": 14,
                        "shipper": 15,
                        "cont": 16,
                        "ets": 17,
                        "eta": 18,
                        "factura": 19,
                        "monto": 20,
                        "flete": 21,
                        "seguro": 22,
                        "interes": 23,
                        "agencia": 24,
                        "prod": 25,
                        "docs": 26,
                        "trans": 27,
                    },
                )
            )

    frames = [f for f in frames if f is not None and not f.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def to_excel_bytes(sheets):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, data in sheets.items():
            data.to_excel(writer, index=False, sheet_name=str(name)[:31])
    return output.getvalue()


def plot_bar(d, x, y, title, color=RG_BLUE, top=12):
    d = d.copy().head(top)
    d = d.sort_values(x, ascending=True)

    money_axis = is_money_col(x)
    if money_axis:
        d["_texto_grafico"] = d[x].apply(usd2)
        hover_template = f"%{{y}}<br>{x}: %{{x:$,.2f}}<extra></extra>"
        xaxis_tickprefix = "$"
        xaxis_tickformat = ",.2f"
    else:
        d["_texto_grafico"] = d[x].apply(lambda v: f"{float(v):,.0f}" if pd.notna(v) else "0")
        hover_template = f"%{{y}}<br>{x}: %{{x:,.0f}}<extra></extra>"
        xaxis_tickprefix = None
        xaxis_tickformat = ",.0f"

    fig = px.bar(d, x=x, y=y, orientation="h", title=title, text="_texto_grafico")
    fig.update_traces(
        marker_color=color,
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(color="white", size=12),
        hovertemplate=hover_template,
        cliponaxis=False,
    )
    fig.update_layout(
        height=430,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=20, r=30, t=50, b=20),
        font=dict(color=RG_DARK_BLUE),
        uniformtext_minsize=10,
        uniformtext_mode="show",
    )
    fig.update_xaxes(tickprefix=xaxis_tickprefix, tickformat=xaxis_tickformat)
    fig.update_yaxes(title=None)
    return fig


def model_summary(motos):
    rows = []
    total = motos["Unidades_Motos"].sum()
    for m in MODEL_PATTERNS:
        cr_units = motos[motos["Estado"].isin(["Almacén", "Puerto"])][m].sum()
        tr_units = motos[motos["Estado"] == "En agua"][m].sum()
        rows.append({"Modelo": m, "Total unidades": cr_units + tr_units, "Costa Rica": cr_units, "Tránsito": tr_units})
    dfm = pd.DataFrame(rows).sort_values("Total unidades", ascending=False)
    dfm["% del total"] = dfm["Total unidades"] / total if total else 0
    return dfm


def get_metrics(filtered):
    motos = filtered[filtered["Tipo"] == "Motocicletas"]
    reps = filtered[filtered["Tipo"] == "Repuestos"]

    def count_rows(tipo=None, estado=None):
        d = filtered
        if tipo:
            d = d[d["Tipo"] == tipo]
        if estado:
            d = d[d["Estado"] == estado]
        return len(d)

    def sum_fob(tipo=None, estado=None):
        d = filtered
        if tipo:
            d = d[d["Tipo"] == tipo]
        if estado:
            d = d[d["Estado"] == estado]
        return d["Monto_FOB"].sum()

    metrics = {
        "motos": motos,
        "reps": reps,
        "motos_alm": count_rows("Motocicletas", "Almacén"),
        "motos_puerto": count_rows("Motocicletas", "Puerto"),
        "motos_agua": count_rows("Motocicletas", "En agua"),
        "rep_alm": count_rows("Repuestos", "Almacén"),
        "rep_puerto": count_rows("Repuestos", "Puerto"),
        "rep_agua": count_rows("Repuestos", "En agua"),
        "sum_fob": sum_fob,
        "count_rows": count_rows,
    }
    metrics["motos_unid_alm"] = motos[motos["Estado"] == "Almacén"]["Unidades_Motos"].sum()
    metrics["motos_unid_puerto"] = motos[motos["Estado"] == "Puerto"]["Unidades_Motos"].sum()
    metrics["motos_unid_agua"] = motos[motos["Estado"] == "En agua"]["Unidades_Motos"].sum()
    metrics["motos_unid_total"] = motos["Unidades_Motos"].sum()
    metrics["pct_motos_transito"] = metrics["motos_unid_agua"] / metrics["motos_unid_total"] if metrics["motos_unid_total"] else 0
    metrics["pct_motos_alm"] = metrics["motos_unid_alm"] / metrics["motos_unid_total"] if metrics["motos_unid_total"] else 0
    return metrics


# ============================================================
# SIDEBAR + DATA
# ============================================================

with st.sidebar:
    logo = Path("rg_logo.png")
    if logo.exists():
        st.image(str(logo), width=165)

    user = st.session_state.get("user", {})
    st.markdown(f"### Hola, {user.get('name','Usuario')} 👋")
    st.caption(f"Rol: {user.get('role','Consulta')}")

    st.markdown("---")
    module = st.radio(
        "Navegación",
        [
            "🏠 Inicio Ejecutivo",
            "📦 Control General",
            "🏍️ Motocicletas",
            "🔧 Repuestos",
            "📈 KPIs Supply",
            "🔎 Buscador",
            "📤 Descargas",
        ],
    )

    uploaded = st.file_uploader("Subir CONTROL CONTENEDORES", type=["xlsx"])

    st.markdown("---")
    st.caption(f"Última visualización: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state["auth"] = False
        st.rerun()


df = parse_workbook(uploaded)
if df.empty:
    st.error("No se detectó información válida en el archivo.")
    st.stop()

filtered = df.copy()
metrics = get_metrics(filtered)
motos = metrics["motos"]
reps = metrics["reps"]
model_df = model_summary(motos)
top5 = model_df.head(5)


# ============================================================
# MODULES
# ============================================================

if module == "🏠 Inicio Ejecutivo":
    hero("RG Executive Analytics Suite", "Portal ejecutivo para seguimiento de contenedores, motocicletas, repuestos y KPIs Supply.")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        metric_card("Total contenedores", num(len(filtered)), "Motos + repuestos", "dark")
    with c2:
        metric_card("FOB total", usd(filtered["Monto_FOB"].sum()), "Monto controlado", "yellow")
    with c3:
        metric_card("Motos controladas", num(metrics["motos_unid_total"]), "Unidades totales", "blue")
    with c4:
        metric_card("Motos en tránsito", num(metrics["motos_unid_agua"]), pct(metrics["pct_motos_transito"]), "orange")
    with c5:
        metric_card("Repuestos tránsito", num(metrics["rep_agua"]), "Contenedores", "green")
    with c6:
        metric_card("Docs pendientes", num((filtered["Estado_Docs"] == "Pendiente / revisar").sum()), "Requiere revisión", "red")

    section("01", "Estado general")
    estado = filtered.groupby(["Tipo", "Estado"], dropna=False).agg(Contenedores=("Contenedor", "count"), FOB=("Monto_FOB", "sum")).reset_index()
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(estado, x="Estado", y="Contenedores", color="Tipo", barmode="group", title="Contenedores por estado", text="Contenedores")
        fig.update_traces(textposition="inside", insidetextanchor="middle")
        fig.update_layout(height=420, plot_bgcolor="white", paper_bgcolor="white", uniformtext_minsize=10, uniformtext_mode="show")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(estado, x="Estado", y="FOB", color="Tipo", barmode="group", title="FOB por estado", text="FOB")
        fig.update_traces(texttemplate="$%{y:,.2f}", textposition="inside", insidetextanchor="middle")
        fig.update_layout(height=420, plot_bgcolor="white", paper_bgcolor="white", uniformtext_minsize=10, uniformtext_mode="show")
        fig.update_yaxes(tickprefix="$", tickformat=",.2f")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f'<div class="insight">Se visualizan {num(len(filtered))} registros, con {usd(filtered["Monto_FOB"].sum())} FOB total. Hay {num(metrics["motos_unid_agua"])} motos en tránsito, {num(metrics["motos_unid_alm"])} motos en almacén y {num(metrics["motos_unid_puerto"])} motos en puerto.</div>',
        unsafe_allow_html=True,
    )


elif module == "📦 Control General":
    hero("Control General de Contenedores", "Resumen de carga en almacén, puerto y tránsito para motocicletas y repuestos.")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        metric_card("Almacén", num(metrics["motos_alm"] + metrics["rep_alm"]), f"Motos {metrics['motos_alm']} / Repuestos {metrics['rep_alm']}", "green")
    with c2:
        metric_card("Ya en puerto", num(metrics["motos_puerto"] + metrics["rep_puerto"]), f"Motos {metrics['motos_puerto']} / Repuestos {metrics['rep_puerto']}", "blue")
    with c3:
        metric_card("En agua", num(metrics["motos_agua"] + metrics["rep_agua"]), f"Motos {metrics['motos_agua']} / Repuestos {metrics['rep_agua']}", "yellow")
    with c4:
        metric_card("Total registros", num(len(filtered)), "Contenedores / cargas", "dark")
    with c5:
        metric_card("FOB total", usd(filtered["Monto_FOB"].sum()), "Motos + Repuestos", "yellow")
    with c6:
        metric_card("Costo logístico", usd(filtered["Costo_Logistico"].sum()), "Flete + seguro + interés", "blue")

    section("01", "Resumen General")
    resumen = pd.DataFrame(
        {
            "Bloque": ["Almacén", "Almacén", "Ya en Puerto", "Ya en Puerto", "En Agua", "En Agua", "TOTAL MOTOCICLETAS", "TOTAL REPUESTOS", "GRAN TOTAL"],
            "Tipo": ["Motocicletas", "Repuestos", "Motocicletas", "Repuestos", "Motocicletas", "Repuestos", "", "", ""],
            "Contenedores": [
                metrics["motos_alm"],
                metrics["rep_alm"],
                metrics["motos_puerto"],
                metrics["rep_puerto"],
                metrics["motos_agua"],
                metrics["rep_agua"],
                metrics["count_rows"]("Motocicletas"),
                metrics["count_rows"]("Repuestos"),
                len(filtered),
            ],
            "Monto US$ FOB": [
                metrics["sum_fob"]("Motocicletas", "Almacén"),
                metrics["sum_fob"]("Repuestos", "Almacén"),
                metrics["sum_fob"]("Motocicletas", "Puerto"),
                metrics["sum_fob"]("Repuestos", "Puerto"),
                metrics["sum_fob"]("Motocicletas", "En agua"),
                metrics["sum_fob"]("Repuestos", "En agua"),
                metrics["sum_fob"]("Motocicletas"),
                metrics["sum_fob"]("Repuestos"),
                filtered["Monto_FOB"].sum(),
            ],
        }
    )
    st.dataframe(
        style_table(resumen),
        use_container_width=True,
        hide_index=True,
    )


elif module == "🏍️ Motocicletas":
    hero("Dashboard Motocicletas", "Vista exclusiva de motocicletas: almacén, puerto, tránsito, FOB, modelos y unidades.")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        metric_card("Total motos", num(metrics["motos_unid_total"]), "Unidades controladas", "dark")
    with c2:
        metric_card("Motos almacén CR", num(metrics["motos_unid_alm"]), "Con fecha de almacén", "green")
    with c3:
        metric_card("Motos puerto", num(metrics["motos_unid_puerto"]), "Costa Rica sin almacén", "blue")
    with c4:
        metric_card("Motos tránsito", num(metrics["motos_unid_agua"]), "En agua", "yellow")
    with c5:
        metric_card("% tránsito", pct(metrics["pct_motos_transito"]), "Peso sobre total", "orange")
    with c6:
        metric_card("FOB motos", usd(metrics["sum_fob"]("Motocicletas")), "Total motocicletas", "blue")

    section("01", "Distribución y modelos")
    col1, col2 = st.columns(2)
    with col1:
        estado_motos = pd.DataFrame(
            {
                "Estado": ["Almacén CR", "Puerto", "Tránsito"],
                "Motos": [metrics["motos_unid_alm"], metrics["motos_unid_puerto"], metrics["motos_unid_agua"]],
            }
        )
        fig = px.pie(estado_motos, values="Motos", names="Estado", title="Distribución de motos")
        fig.update_traces(textinfo="label+percent+value")
        fig.update_layout(height=420, paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.plotly_chart(plot_bar(top5, "Total unidades", "Modelo", "Top 5 modelos", RG_BLUE, 5), use_container_width=True)

    st.subheader("Resumen por modelo")
    model_tabla = model_df.assign(**{"% del total": model_df["% del total"].map(pct)})
    st.dataframe(style_table(model_tabla), use_container_width=True, hide_index=True)

    st.markdown(
        f'<div class="insight">Se controlan {num(metrics["motos_unid_total"])} motos: {num(metrics["motos_unid_agua"])} en tránsito ({pct(metrics["pct_motos_transito"])}), {num(metrics["motos_unid_alm"])} en almacén y {num(metrics["motos_unid_puerto"])} en puerto.</div>',
        unsafe_allow_html=True,
    )


elif module == "🔧 Repuestos":
    hero("Dashboard Repuestos", "Vista exclusiva de repuestos: almacén, puerto, tránsito, FOB, agencias y documentos.")

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Cont. repuestos", num(len(reps)), "Total registros", "dark")
    with c2:
        metric_card("Repuestos almacén", num(metrics["rep_alm"]), "Con fecha almacén", "green")
    with c3:
        metric_card("Repuestos puerto", num(metrics["rep_puerto"]), "Costa Rica sin almacén", "blue")
    with c4:
        metric_card("Repuestos tránsito", num(metrics["rep_agua"]), "En agua", "yellow")
    with c5:
        metric_card("FOB repuestos", usd(metrics["sum_fob"]("Repuestos")), "Total repuestos", "blue")

    section("01", "Repuestos por estado")
    col1, col2 = st.columns(2)
    rep_estado = reps.groupby("Estado").agg(Contenedores=("Contenedor", "count"), FOB=("Monto_FOB", "sum")).reset_index()
    with col1:
        fig = px.pie(rep_estado, values="Contenedores", names="Estado", title="Distribución de contenedores repuestos")
        fig.update_traces(textinfo="label+percent+value")
        fig.update_layout(height=420, paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        agencia = reps.groupby("Agencia").agg(Contenedores=("Contenedor", "count"), FOB=("Monto_FOB", "sum")).sort_values("FOB", ascending=False).reset_index()
        st.plotly_chart(plot_bar(agencia, "FOB", "Agencia", "Top agencias por FOB", RG_RED, 10), use_container_width=True)

    reps_tabla = reps.copy()
    st.dataframe(
        style_table(reps_tabla[["Estado", "Shipper", "Contenedor", "ETA", "Factura", "Monto_FOB", "Agencia", "Productos", "Docs", "Estado_Docs"]]),
        use_container_width=True,
        hide_index=True,
    )


elif module == "📈 KPIs Supply":
    hero("KPIs Supply", "Indicadores ejecutivos para seguimiento de disponibilidad, tránsito y composición por modelos.")

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        metric_card("Motos CR", num(metrics["motos_unid_alm"] + metrics["motos_unid_puerto"]), "Almacén + puerto", "blue")
    with k2:
        metric_card("Motos tránsito", num(metrics["motos_unid_agua"]), "En agua", "yellow")
    with k3:
        metric_card("Motos almacén", num(metrics["motos_unid_alm"]), "Listas en CR", "green")
    with k4:
        metric_card("Motos puerto", num(metrics["motos_unid_puerto"]), "Pendiente almacén", "orange")
    with k5:
        metric_card("Total motos", num(metrics["motos_unid_total"]), "Todas las unidades", "dark")
    with k6:
        metric_card("% tránsito", pct(metrics["pct_motos_transito"]), "Peso tránsito", "red" if metrics["pct_motos_transito"] > 0.6 else "green")

    section("01", "Ranking por modelo")
    model_tabla = model_df.assign(**{"% del total": model_df["% del total"].map(pct)})
    st.dataframe(style_table(model_tabla), use_container_width=True, hide_index=True)


elif module == "🔎 Buscador":
    hero("Buscador Inteligente", "Busca por contenedor, factura, modelo, shipper, agencia o producto.")
    query = st.text_input("Buscar", placeholder="Ejemplo: LX200, LY002066, MRKU, BASHAN, CARIBEX...")
    if query:
        q = query.lower()
        mask = (
            filtered["Contenedor"].astype(str).str.lower().str.contains(q, na=False)
            | filtered["Factura"].astype(str).str.lower().str.contains(q, na=False)
            | filtered["Productos"].astype(str).str.lower().str.contains(q, na=False)
            | filtered["Shipper"].astype(str).str.lower().str.contains(q, na=False)
            | filtered["Agencia"].astype(str).str.lower().str.contains(q, na=False)
        )
        result = filtered[mask].copy()
        result_tabla = result.copy()
        c1, c2 = st.columns([1, 5])
        with c1:
            metric_card("Resultados", num(len(result)), "Coincidencias", "blue")
        st.dataframe(style_table(result_tabla), use_container_width=True, hide_index=True)
    else:
        st.info("Escribe una palabra, factura, contenedor o modelo para buscar.")


elif module == "📤 Descargas":
    hero("Descargas", "Exporta información y resúmenes ejecutivos.")
    resumen = filtered.groupby(["Tipo", "Estado"]).agg(Contenedores=("Contenedor", "count"), FOB=("Monto_FOB", "sum")).reset_index()
    excel_bytes = to_excel_bytes(
        {
            "Base completa": filtered,
            "Motocicletas": motos,
            "Repuestos": reps,
            "Resumen": resumen,
            "Resumen modelos": model_df,
        }
    )
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "Descargar base CSV",
            data=filtered.to_csv(index=False).encode("utf-8-sig"),
            file_name="rg_executive_suite_base.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "Descargar reporte Excel",
            data=excel_bytes,
            file_name="RG_Executive_Suite_Reporte.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

st.markdown("---")
st.caption("RG Executive Suite v6.0 · Inicio Ejecutivo · Control General · Motocicletas · Repuestos · KPIs Supply · Buscador · Descargas.")
