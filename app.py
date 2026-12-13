import streamlit as st
import sqlite3, io, os, re, json, hashlib, secrets, zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageOps
import qrcode
import pandas as pd

st.set_page_config(
    page_title="QR Studio Pro",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB = "qr_studio.db"
Path("output").mkdir(exist_ok=True)
Path("assets").mkdir(exist_ok=True)

# ---------- DATABASE ----------

def connect():
    return sqlite3.connect(DB)

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            created TEXT
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS qrs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            name TEXT,
            kind TEXT,
            content TEXT,
            created TEXT
        )""")
init_db()

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 310000
    ).hex()
    return salt + "$" + digest

def verify_password(password, stored):
    try:
        salt, digest = stored.split("$")
        return secrets.compare_digest(hash_password(password, salt), stored)
    except Exception:
        return False

def save_qr(name, kind, content):
    with connect() as db:
        db.execute(
            "INSERT INTO qrs(username,name,kind,content,created) VALUES(?,?,?,?,?)",
            (st.session_state.user, name, kind, content,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

def get_qrs():
    with connect() as db:
        return pd.read_sql_query(
            "SELECT id,name,kind,content,created FROM qrs WHERE username=? ORDER BY id DESC",
            db, params=(st.session_state.user,)
        )

# ---------- DESIGN ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html,body,[class*="css"] {font-family:Inter,sans-serif;}
.stApp {
 background:linear-gradient(135deg,#eef2ff,#f8fafc,#ecfeff);
}
[data-testid="stSidebar"] {
 background:linear-gradient(180deg,#111827,#312e81,#4f46e5);
}
[data-testid="stSidebar"] * {color:white;}
.hero {
 background:linear-gradient(120deg,#312e81,#7c3aed,#0891b2);
 color:white;padding:32px;border-radius:22px;margin-bottom:24px;
 box-shadow:0 12px 35px #4338ca30;
}
.hero h1 {color:white;font-size:36px;font-weight:800;margin:0;}
.hero p {color:#e0e7ff;margin:8px 0 0;}
.panel {
 background:white;padding:20px;border-radius:17px;
 border:1px solid #e0e7ff;margin-bottom:14px;
 box-shadow:0 5px 20px #312e8110;
}
.stButton>button {
 background:linear-gradient(100deg,#4f46e5,#7c3aed);
 color:white;border:0;border-radius:11px;font-weight:700;
 min-height:43px;
}
.stButton>button:hover {color:white;border:0;}
.stDownloadButton>button {
 background:linear-gradient(100deg,#0891b2,#2563eb);
 color:white;border:0;border-radius:11px;font-weight:700;
}
.metric {
 background:white;border:1px solid #ddd6fe;
 padding:18px;border-radius:15px;
}
.metric h2 {color:#4f46e5;margin:0;}
.metric p {color:#64748b;margin:4px 0 0;}
.footer {text-align:center;color:#64748b;padding:25px;}
</style>
""", unsafe_allow_html=True)

# ---------- AUTHENTICATION ----------

if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.markdown("""
    <div class="hero">
    <h1>✨ QR STUDIO PRO</h1>
    <p>Your professional QR creation and management platform.</p>
    </div>
    """, unsafe_allow_html=True)

    login, signup = st.tabs(["🔐 Login", "✨ Create Account"])

    with login:
        with st.form("login_form"):
            username = st.text_input("Username").strip()
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("LOGIN", use_container_width=True)

        if submit:
            with connect() as db:
                row = db.execute(
                    "SELECT password FROM users WHERE username=?",
                    (username,)
                ).fetchone()
            if row and verify_password(password, row[0]):
                st.session_state.user = username
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with signup:
        with st.form("signup_form"):
            new_user = st.text_input("Choose Username")
            p1 = st.text_input("Create Password", type="password")
            p2 = st.text_input("Confirm Password", type="password")
            create = st.form_submit_button("CREATE ACCOUNT", use_container_width=True)

        if create:
            if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", new_user):
                st.error("Username must be 3-30 characters: letters, numbers or underscore.")
            elif len(p1) < 8:
                st.error("Password must contain at least 8 characters.")
            elif p1 != p2:
                st.error("Passwords do not match.")
            else:
                try:
                    with connect() as db:
                        db.execute(
                            "INSERT INTO users VALUES(?,?,?)",
                            (new_user, hash_password(p1),
                             datetime.now().isoformat())
                        )
                    st.success("Account created. Please login.")
                except sqlite3.IntegrityError:
                    st.error("Username already exists.")

    st.stop()

# ---------- QR ENGINE ----------

def make_data(kind, value, extra=None):
    extra = extra or {}

    if kind == "Email":
        return "mailto:" + value
    if kind == "Phone":
        return "tel:" + value
    if kind == "WhatsApp":
        number = re.sub(r"\D", "", value)
        return "https://wa.me/" + number
    if kind == "Wi-Fi":
        ssid = extra.get("ssid", "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace(":", "\\:")
        password = extra.get("password", "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace(":", "\\:")
        return f"WIFI:T:{extra.get('security','WPA')};S:{ssid};P:{password};;"
    if kind == "UPI":
        return f"upi://pay?pa={extra.get('upi','')}&pn={extra.get('payee','')}&am={extra.get('amount','')}&cu=INR"
    if kind == "vCard":
        return (
            "BEGIN:VCARD\nVERSION:3.0\n"
            f"FN:{extra.get('name','')}\n"
            f"TEL:{extra.get('phone','')}\n"
            f"EMAIL:{extra.get('email','')}\n"
            f"ORG:{extra.get('company','')}\n"
            "END:VCARD"
        )
    if kind == "Maps":
        return "https://www.google.com/maps/search/?api=1&query=" + value.replace(" ", "+")
    return value

def create_image(data, color, bg, box, border, correction,
                 logo=None, gradient=False):
    levels = {
        "L":qrcode.constants.ERROR_CORRECT_L,
        "M":qrcode.constants.ERROR_CORRECT_M,
        "Q":qrcode.constants.ERROR_CORRECT_Q,
        "H":qrcode.constants.ERROR_CORRECT_H
    }
    qr = qrcode.QRCode(
        version=None, error_correction=levels[correction],
        box_size=box, border=border
    )
    qr.add_data(data)
    qr.make(fit=True)

    base = qr.make_image(fill_color="black",back_color="white").convert("L")
    mask = base.point(lambda p: 255 if p < 128 else 0)

    background = Image.new("RGB", base.size, bg)

    if gradient:
        grad = Image.linear_gradient("L").resize(base.size)
        fill = ImageOps.colorize(grad, color, "#06B6D4")
    else:
        fill = Image.new("RGB", base.size, color)

    image = Image.composite(fill, background, mask).convert("RGBA")

    if logo:
        try:
            mark = Image.open(io.BytesIO(logo)).convert("RGBA")
            max_size = image.width // 4
            mark.thumbnail((max_size, max_size))
            x = (image.width-mark.width)//2
            y = (image.height-mark.height)//2
            pad = max(5, image.width//70)
            Image.new("RGBA",
                (mark.width+pad*2,mark.height+pad*2),
                "white"
            )
            from PIL import ImageDraw
            draw = ImageDraw.Draw(image)
            draw.rounded_rectangle(
                (x-pad,y-pad,x+mark.width+pad,y+mark.height+pad),
                radius=12,fill="white"
            )
            image.alpha_composite(mark,(x,y))
        except Exception:
            pass

    return image, qr

def image_bytes(image, fmt="PNG"):
    b=io.BytesIO()
    image.convert("RGB").save(b,format=fmt)
    return b.getvalue()

def pdf_bytes(image, title):
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    b=io.BytesIO()
    c=canvas.Canvas(b,pagesize=A4)
    w,h=A4
    c.setFont("Helvetica-Bold",20)
    c.drawCentredString(w/2,h-75,title[:60])
    c.drawImage(ImageReader(image.convert("RGB")),w/2-125,h-400,
                250,250,preserveAspectRatio=True)
    c.setFont("Helvetica",10)
    c.drawCentredString(w/2,h-440,"Generated with QR Studio Pro")
    c.save()
    return b.getvalue()


# ---------- MODULE NAVIGATION INTEGRATION ----------

from modules.registry import MODULES
from modules.dashboard import render_dashboard
from modules.logo_maker import render_logo_maker
from modules.image_studio import render_image_studio
from modules.pdf_studio import render_pdf_studio
from modules.barcode_generator import render_barcode_generator
from modules.business_card import render_business_card
from modules.bulk_tools import render_bulk_tools
from modules.analytics import render_analytics

available_modules = [
    item for item in MODULES
    if item["id"] != "admin"
]

default_index = next(
    i for i, item in enumerate(available_modules)
    if item["id"] == "qr_studio"
)

selected_module = st.sidebar.selectbox(
    "CREATIVE STUDIO MODULES",
    available_modules,
    index=default_index,
    format_func=lambda item: f"{item['icon']} {item['name']}",
    key="creative_studio_module"
)

module_id = selected_module["id"]

if module_id == "dashboard":
    render_dashboard(st.session_state.user, db_path=DB)
elif module_id == "logo_maker":
    render_logo_maker()
elif module_id == "image_studio":
    render_image_studio()
elif module_id == "pdf_studio":
    render_pdf_studio()
elif module_id == "barcode_generator":
    render_barcode_generator()
elif module_id == "business_card":
    render_business_card()
elif module_id == "bulk_tools":
    render_bulk_tools()
elif module_id == "analytics":
    render_analytics(db_path=DB)

if module_id != "qr_studio":
    st.stop()

# ---------- END MODULE NAVIGATION INTEGRATION ----------

# ---------- SIDEBAR ----------

with st.sidebar:
    st.markdown("# ✨ QR STUDIO PRO")
    st.caption("PROFESSIONAL QR MANAGEMENT")
    st.divider()
    st.markdown(f"### 👤 {st.session_state.user}")
    st.caption("Personal Workspace")
    if st.button("🚪 Logout",use_container_width=True):
        st.session_state.user = None
        st.rerun()
    st.divider()
    st.markdown("### 🎨 Global Design")
    color=st.color_picker("QR Color","#4F46E5")
    bg=st.color_picker("Background","#FFFFFF")
    gradient=st.toggle("Gradient QR",False)
    box=st.slider("Resolution",5,20,10)
    border=st.slider("Border",1,10,4)
    correction=st.selectbox("Error Correction",["L","M","Q","H"],index=2)
    st.caption("Logo works best with H error correction.")

# ---------- DASHBOARD ----------

history=get_qrs()
total=len(history)

st.markdown("""
<div class="hero">
<h1>✨ Welcome to QR Studio Pro</h1>
<p>Create, customize, manage and export your QR codes.</p>
</div>
""",unsafe_allow_html=True)

a,b,c=st.columns(3)
for col,value,label in [
    (a,total,"Your QR Codes"),
    (b,history["kind"].nunique() if total else 0,"QR Categories"),
    (c,history["created"].nunique() if total else 0,"Creation Sessions")
]:
    with col:
        st.markdown(
            f'<div class="metric"><h2>{value}</h2><p>{label}</p></div>',
            unsafe_allow_html=True
        )

create_tab,bulk_tab,manage_tab,analytics_tab,help_tab=st.tabs([
    "✨ QR DESIGNER","📦 BULK GENERATOR",
    "🗂️ MY QR CODES","📊 ANALYTICS","📖 HELP"
])

# ---------- QR DESIGNER ----------

with create_tab:
    st.markdown("## Create a New QR Code")
    left,right=st.columns([1.1,0.9],gap="large")

    with left:
        kind=st.selectbox("Content Type",[
            "Text","Website","Image URL","Video URL","PDF URL",
            "Email","Phone","WhatsApp","Wi-Fi","UPI",
            "vCard","Maps","Instagram","YouTube","Facebook","Custom"
        ])
        value=""
        extra={}
        if kind=="Wi-Fi":
            extra["ssid"]=st.text_input("Wi-Fi Name")
            extra["password"]=st.text_input("Wi-Fi Password",type="password")
            extra["security"]=st.selectbox("Security",["WPA","WEP","nopass"])
        elif kind=="UPI":
            extra["upi"]=st.text_input("UPI ID",placeholder="name@bank")
            extra["payee"]=st.text_input("Payee Name")
            extra["amount"]=st.text_input("Amount (optional)")
        elif kind=="vCard":
            extra["name"]=st.text_input("Full Name")
            extra["phone"]=st.text_input("Phone")
            extra["email"]=st.text_input("Email")
            extra["company"]=st.text_input("Company")
        else:
            placeholder="Enter your content or URL..."
            value=st.text_area("Content",height=120,placeholder=placeholder)

        if kind=="Instagram":
            value="https://instagram.com/"+value.strip().lstrip("@").strip("/") if value else ""
        elif kind=="YouTube":
            value=value if value.startswith("http") else "https://youtube.com/"+value if value else ""
        elif kind=="Facebook":
            value=value if value.startswith("http") else "https://facebook.com/"+value if value else ""

        logo_file=st.file_uploader("Upload Logo (optional)",type=["png","jpg","jpeg"])
        logo=logo_file.getvalue() if logo_file else None
        file_name=st.text_input("QR File Name","my_qr")
        fmt=st.selectbox("Export Format",["PNG","JPG","SVG","PDF"])
        generate=st.button("🚀 GENERATE QR CODE",use_container_width=True)

    with right:
        st.markdown('<div class="panel"><h3>🎨 Design Preview</h3><p>Customize your QR using the sidebar.</p></div>',unsafe_allow_html=True)
        st.write("QR Color:",color)
        st.write("Background:",bg)
        st.write("Gradient:", "Enabled" if gradient else "Disabled")
        st.write("Error Correction:",correction)
        st.info("A QR code stores your selected content or link. It does not store the actual image, video or PDF file.")

    if generate:
        try:
            data=make_data(kind,value,extra)
            if not data.strip() or (kind=="Wi-Fi" and not extra["ssid"]) or (kind=="UPI" and not extra["upi"]) or (kind=="vCard" and not extra["name"]):
                st.warning("Please complete the required content.")
            else:
                image,qr=create_image(
                    data,color,bg,box,border,
                    "H" if logo else correction,logo,gradient
                )
                save_qr(file_name,kind,data)
                st.session_state.last_image=image
                st.session_state.last_data=data
                st.session_state.last_name=file_name
                st.session_state.last_kind=kind

                st.success("QR Code created and saved to your history!")
                st.image(image,width=330)

                if fmt=="PNG":
                    payload=image_bytes(image,"PNG")
                    mime,ext="image/png","png"
                elif fmt=="JPG":
                    payload=image_bytes(image,"JPEG")
                    mime,ext="image/jpeg","jpg"
                elif fmt=="PDF":
                    payload=pdf_bytes(image,file_name)
                    mime,ext="application/pdf","pdf"
                else:
                    svg=qr.make_image(
                        image_factory=__import__(
                            "qrcode.image.svg",fromlist=["SvgPathImage"]
                        ).SvgPathImage,
                        fill_color=color,back_color=bg
                    )
                    sb=io.BytesIO()
                    svg.save(sb)
                    payload=sb.getvalue()
                    mime,ext="image/svg+xml","svg"

                st.download_button(
                    "⬇️ DOWNLOAD QR CODE",
                    payload,
                    f"{re.sub(r'[^A-Za-z0-9_-]','_',file_name)}.{ext}",
                    mime=mime,
                    use_container_width=True
                )
        except Exception as e:
            st.error(f"Could not create QR: {e}")

# ---------- BULK GENERATOR ----------

with bulk_tab:
    st.markdown("## Bulk QR Code Generator")
    st.write("Upload a CSV/Excel file or enter multiple values.")

    upload=st.file_uploader("Upload CSV or Excel",type=["csv","xlsx"])
    entries=st.text_area(
        "Or enter one URL/text per line",
        height=150,
        placeholder="https://example.com\nHello World"
    )
    bulk_name=st.text_input("ZIP File Name","QR_Bulk_Export")

    if st.button("⚡ GENERATE BULK QR CODES",use_container_width=True):
        lines=[]
        try:
            if upload:
                if upload.name.lower().endswith(".csv"):
                    df=pd.read_csv(upload)
                else:
                    df=pd.read_excel(upload)
                lines=df.iloc[:,0].dropna().astype(str).tolist()
            else:
                lines=[x.strip() for x in entries.splitlines() if x.strip()]

            if not lines:
                st.warning("Please provide some entries.")
            elif len(lines)>5000:
                st.error("Maximum 5000 QR codes per batch.")
            else:
                archive=io.BytesIO()
                with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
                    for i,line in enumerate(lines,1):
                        image,_=create_image(
                            line,color,bg,box,border,correction,
                            None,gradient
                        )
                        z.writestr(
                            f"QR_{i:04d}.png",
                            image_bytes(image,"PNG")
                        )
                        save_qr(f"Bulk_{i}", "Bulk",line)

                st.success(f"{len(lines)} QR codes generated and saved!")
                st.download_button(
                    "⬇️ DOWNLOAD ALL QR CODES",
                    archive.getvalue(),
                    bulk_name+".zip",
                    mime="application/zip",
                    use_container_width=True
                )
        except Exception as e:
            st.error(f"Bulk generation error: {e}")

# ---------- QR MANAGEMENT ----------

with manage_tab:
    st.markdown("## My Saved QR Codes")
    history=get_qrs()

    if history.empty:
        st.info("Your saved QR codes will appear here.")
    else:
        search=st.text_input("🔍 Search by name or category")
        shown=history[
            history["name"].str.contains(search,case=False,na=False) |
            history["kind"].str.contains(search,case=False,na=False)
        ] if search else history

        st.dataframe(
            shown[["id","name","kind","created"]],
            use_container_width=True,
            hide_index=True
        )

        selected=st.selectbox(
            "Select QR to manage",
            shown["id"].tolist(),
            format_func=lambda x: (
                str(shown.loc[shown["id"]==x,"name"].iloc[0])+
                " — "+str(shown.loc[shown["id"]==x,"kind"].iloc[0])
            )
        )

        if selected:
            row=shown[shown["id"]==selected].iloc[0]
            st.write("Content:",row["content"])
            x,y=st.columns(2)
            with x:
                if st.button("🔄 Preview Selected QR",use_container_width=True):
                    im,_=create_image(
                        row["content"],color,bg,box,border,correction
                    )
                    st.image(im,width=280)
                    st.download_button(
                        "Download Selected QR",
                        image_bytes(im),
                        f"QR_{selected}.png",
                        "image/png"
                    )
            with y:
                if st.button("🗑️ DELETE QR",use_container_width=True):
                    with connect() as db:
                        db.execute(
                            "DELETE FROM qrs WHERE id=? AND username=?",
                            (int(selected),st.session_state.user)
                        )
                    st.rerun()

        st.download_button(
            "⬇️ EXPORT HISTORY CSV",
            shown.to_csv(index=False).encode("utf-8-sig"),
            "QR_History.csv",
            "text/csv"
        )

# ---------- ANALYTICS ----------

with analytics_tab:
    st.markdown("## Your QR Analytics")
    history=get_qrs()
    if history.empty:
        st.info("Create QR codes to see your statistics.")
    else:
        x,y=st.columns(2)
        with x:
            st.markdown("### QR by Category")
            st.bar_chart(history["kind"].value_counts())
        with y:
            st.markdown("### QR Creation Timeline")
            dates=pd.to_datetime(history["created"],errors="coerce")
            timeline=dates.dt.date.value_counts().sort_index()
            st.line_chart(timeline)

        st.markdown("### Recent QR Activity")
        st.dataframe(
            history[["name","kind","created"]].head(20),
            use_container_width=True,
            hide_index=True
        )
        st.caption("These are QR creation statistics, not scan counts. Scan tracking requires a public redirect service.")

# ---------- HELP ----------

with help_tab:
    st.markdown("## Help & Instructions")
    guides=[
        ("Website QR","Share website links."),
        ("Wi-Fi QR","Let people connect to your network."),
        ("UPI QR","Create payment links using your UPI ID."),
        ("vCard QR","Share contact details."),
        ("Maps QR","Share a Google Maps location."),
        ("Logo QR","Upload your brand logo. High error correction is applied."),
        ("Bulk QR","Upload the first column of a CSV/Excel file."),
        ("History","Saved QR codes are stored in the local SQLite database.")
    ]
    for title,desc in guides:
        with st.expander(title):
            st.write(desc)

    st.warning(
        "Important: Static QR codes cannot change their destination after printing. "
        "Dynamic QR codes and scan analytics require a publicly hosted redirect backend. "
        "Never use a generated payment QR without verifying the payee and amount."
    )

st.markdown(
    '<div class="footer">✨ QR STUDIO PRO | Professional QR Management Platform</div>',
    unsafe_allow_html=True
)
