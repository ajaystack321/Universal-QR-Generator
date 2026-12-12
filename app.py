import io,re,zipfile
from pathlib import Path
import streamlit as st
import qrcode
from qrcode.image.svg import SvgPathImage

st.set_page_config(
    page_title="QR Studio Pro",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html,body,[class*="css"] {
    font-family:'Inter',sans-serif;
}
.stApp {
    background:linear-gradient(135deg,#eef2ff 0%,#f8faff 50%,#ecfeff 100%);
}
[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#111827,#312e81,#4338ca);
}
[data-testid="stSidebar"] * {
    color:white !important;
}
.hero {
    background:linear-gradient(120deg,#4f46e5,#7c3aed,#0891b2);
    padding:38px 35px;
    border-radius:22px;
    color:white;
    margin-bottom:25px;
    box-shadow:0 12px 35px #4338ca30;
}
.hero h1 {
    color:white;
    font-size:38px;
    font-weight:800;
    margin:0;
}
.hero p {
    color:#e0e7ff;
    font-size:15px;
}
.card {
    background:white;
    padding:22px;
    border-radius:18px;
    border:1px solid #e0e7ff;
    box-shadow:0 5px 20px #312e8110;
    margin-bottom:16px;
}
.card h3 {color:#312e81;}
.stat {
    background:linear-gradient(135deg,#ffffff,#eef2ff);
    padding:20px;
    border-radius:16px;
    border:1px solid #ddd6fe;
}
.stat h2 {color:#4f46e5;margin:0;}
.stat p {color:#64748b;margin:4px 0 0;}
.stButton>button {
    background:linear-gradient(100deg,#4f46e5,#7c3aed);
    color:white;
    border:0;
    border-radius:12px;
    padding:12px 20px;
    font-weight:700;
    transition:0.25s;
}
.stButton>button:hover {
    background:linear-gradient(100deg,#3730a3,#6d28d9);
    color:white;
    transform:translateY(-2px);
    box-shadow:0 7px 20px #4f46e550;
}
.stDownloadButton>button {
    background:linear-gradient(100deg,#0891b2,#2563eb);
    color:white;
    border:0;
    border-radius:12px;
    font-weight:700;
}
div[data-baseweb="tab-list"] {
    gap:10px;
}
button[data-baseweb="tab"] {
    background:white;
    border-radius:10px;
    padding:12px 20px;
}
[data-testid="stImage"] img {
    border-radius:16px;
}
.footer {
    text-align:center;
    color:#64748b;
    padding:25px;
    font-size:13px;
}
</style>
""",unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>✨ QR STUDIO PRO</h1>
<p>Create beautiful, customizable and professional QR codes in seconds.</p>
</div>
""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ✨ QR STUDIO PRO")
    st.caption("CREATIVE QR GENERATOR")
    st.divider()
    st.markdown("### 🎨 Design Settings")
    color=st.color_picker("QR Color","#4F46E5")
    bg=st.color_picker("Background Color","#FFFFFF")
    size=st.slider("QR Resolution",5,20,10)
    border=st.slider("QR Border",1,10,4)
    correction=st.selectbox("Error Correction",["L","M","Q","H"],index=2)
    st.divider()
    st.markdown("### 💎 Features")
    st.markdown("✓ Custom QR Design")
    st.markdown("✓ Multiple Formats")
    st.markdown("✓ Bulk QR Generator")
    st.markdown("✓ Instant Download")

def make_qr(data):
    levels={
        "L":qrcode.constants.ERROR_CORRECT_L,
        "M":qrcode.constants.ERROR_CORRECT_M,
        "Q":qrcode.constants.ERROR_CORRECT_Q,
        "H":qrcode.constants.ERROR_CORRECT_H
    }
    qr=qrcode.QRCode(
        error_correction=levels[correction],
        box_size=size,
        border=border
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr

def safe_name(name):
    name=re.sub(r'[^\w-]+','_',name).strip('_')
    return name or "my_qr"

tab1,tab2,tab3=st.tabs([
    "✨ CREATE QR",
    "📦 BULK GENERATOR",
    "📖 HELP & GUIDE"
])

with tab1:
    st.markdown("## Create Your QR Code")
    st.caption("Choose your content, customize your design and download.")

    left,right=st.columns([1.15,0.85],gap="large")

    with left:
        st.markdown('<div class="card"><h3>📝 QR Content</h3></div>',unsafe_allow_html=True)
        kind=st.selectbox("Select QR Type",[
            "Text","Website Link","Image URL","Video URL",
            "PDF URL","Email","Phone","WhatsApp","Wi-Fi","Custom"
        ])

        data=""

        if kind=="Wi-Fi":
            ssid=st.text_input("Wi-Fi Network Name")
            password=st.text_input("Wi-Fi Password",type="password")
            security=st.selectbox("Security Type",["WPA","WEP","nopass"])
            data=f"WIFI:T:{security};S:{ssid};P:{password};;"

        else:
            value=st.text_area("Enter Your Content",height=130,
                               placeholder="Enter text, URL or information here...")
            if kind=="Email":
                data="mailto:"+value if value else ""
            elif kind=="Phone":
                data="tel:"+value if value else ""
            elif kind=="WhatsApp":
                number=re.sub(r"\D","",value)
                data="https://wa.me/"+number if number else ""
            else:
                data=value

        st.markdown("### ⚙️ Export Settings")
        fmt=st.selectbox("Download Format",["PNG","JPG","SVG"])
        name=st.text_input("File Name","my_qr")

        generate=st.button("✨ GENERATE QR CODE",type="primary",use_container_width=True)

    with right:
        st.markdown('<div class="card"><h3>🎨 Live Design Settings</h3><p>Customize your QR appearance using the sidebar settings.</p></div>',unsafe_allow_html=True)
        st.markdown(f"""
        <div class="stat">
        <h2>PRO DESIGN</h2>
        <p>QR Color: {color} &nbsp; | &nbsp; Background: {bg}</p>
        <p>Resolution: {size} &nbsp; | &nbsp; Error Correction: {correction}</p>
        </div>
        """,unsafe_allow_html=True)

    if generate:
        if data.strip():
            try:
                qr=make_qr(data)
                image=qr.make_image(fill_color=color,back_color=bg).convert("RGB")

                st.markdown("### 🎉 Your QR Code is Ready!")
                c1,c2=st.columns([1,1])

                with c1:
                    st.image(image,width=300)

                with c2:
                    st.markdown("#### Download Your QR")
                    st.success("QR Code Generated Successfully!")
                    st.write("Format:",fmt)
                    st.write("File:",safe_name(name))

                    buf=io.BytesIO()
                    if fmt=="SVG":
                        qr.make_image(
                            image_factory=SvgPathImage,
                            fill_color=color,
                            back_color=bg
                        ).save(buf)
                        mime,ext="image/svg+xml","svg"
                    else:
                        image.save(buf,format=fmt)
                        mime="image/jpeg" if fmt=="JPG" else "image/png"
                        ext=fmt.lower()

                    st.download_button(
                        "⬇️ DOWNLOAD QR CODE",
                        buf.getvalue(),
                        f"{safe_name(name)}.{ext}",
                        mime=mime,
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"Error: {e}")
        else:
            st.warning("Please enter your content first.")

with tab2:
    st.markdown("## 📦 Bulk QR Generator")
    st.caption("Generate multiple QR codes and download them together.")

    entries=st.text_area(
        "Enter one URL or text per line",
        height=200,
        placeholder="https://example.com\nHello World\nhttps://google.com"
    )

    if st.button("🚀 GENERATE ALL QR CODES",use_container_width=True):
        lines=[x.strip() for x in entries.splitlines() if x.strip()]

        if lines:
            try:
                archive=io.BytesIO()
                with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
                    for i,line in enumerate(lines,1):
                        qr=make_qr(line)
                        image=qr.make_image(
                            fill_color=color,
                            back_color=bg
                        ).convert("RGB")
                        b=io.BytesIO()
                        image.save(b,format="PNG")
                        z.writestr(f"QR_{i}.png",b.getvalue())

                st.success(f"Successfully created {len(lines)} QR codes!")
                st.download_button(
                    "⬇️ DOWNLOAD ALL QR CODES (ZIP)",
                    archive.getvalue(),
                    "QR_Studio_Bulk.zip",
                    mime="application/zip",
                    use_container_width=True
                )
            except Exception as e:
                st.error(str(e))
        else:
            st.warning("Enter at least one item.")

with tab3:
    st.markdown("## 📖 How To Use QR Studio")
    instructions=[
        ("📝 Text QR","Convert any text or message into a QR code."),
        ("🌐 Website QR","Share website links instantly."),
        ("🖼️ Image QR","Create QR codes for shareable image URLs."),
        ("🎬 Video QR","Share online video links."),
        ("📄 PDF QR","Share online PDF documents."),
        ("📧 Email QR","Create an email shortcut."),
        ("📱 Phone & WhatsApp","Make contact and WhatsApp QR codes."),
        ("📶 Wi-Fi QR","Allow people to connect to Wi-Fi."),
        ("📦 Bulk QR","Generate multiple QR codes in one ZIP.")
    ]

    for title,desc in instructions:
        st.markdown(f"""
        <div class="card">
        <b>{title}</b><br>
        <span style="color:#64748b">{desc}</span>
        </div>
        """,unsafe_allow_html=True)

    st.info("Images, videos and PDFs are represented by their online URLs. The actual files are not embedded inside the QR code.")

st.markdown("""
<div class="footer">
✨ QR STUDIO PRO | Professional QR Generator<br>
Designed for creativity and productivity.
</div>
""",unsafe_allow_html=True)
