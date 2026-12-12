import io,re,zipfile
from pathlib import Path
import streamlit as st
import qrcode
from qrcode.image.svg import SvgPathImage

st.set_page_config(page_title="Universal QR Studio",page_icon="▦",layout="wide")
st.title("Universal QR Code Generator")
st.write("Create QR codes for text, links, images, videos, PDF, Wi-Fi and more.")

with st.sidebar:
    st.header("QR Design")
    color=st.color_picker("QR Color","#111827")
    bg=st.color_picker("Background","#FFFFFF")
    size=st.slider("QR Size",4,20,10)
    border=st.slider("Border",1,10,4)
    correction=st.selectbox("Error Correction",["L","M","Q","H"],index=1)

def make(data):
    levels={"L":qrcode.constants.ERROR_CORRECT_L,"M":qrcode.constants.ERROR_CORRECT_M,"Q":qrcode.constants.ERROR_CORRECT_Q,"H":qrcode.constants.ERROR_CORRECT_H}
    qr=qrcode.QRCode(error_correction=levels[correction],box_size=size,border=border)
    qr.add_data(data)
    qr.make(fit=True)
    return qr

tab1,tab2,tab3=st.tabs(["Create QR","Bulk QR","Instructions"])

with tab1:
    kind=st.selectbox("Content Type",["Text","Website Link","Image URL","Video URL","PDF URL","Email","Phone","WhatsApp","Wi-Fi","Custom"])
    if kind=="Wi-Fi":
        ssid=st.text_input("Wi-Fi Name")
        password=st.text_input("Wi-Fi Password",type="password")
        security=st.selectbox("Security",["WPA","WEP","nopass"])
        data=f"WIFI:T:{security};S:{ssid};P:{password};;"
    else:
        value=st.text_area("Enter Content")
        if kind=="Email": data="mailto:"+value
        elif kind=="Phone": data="tel:"+value
        elif kind=="WhatsApp": data="https://wa.me/"+re.sub(r"\D","",value)
        else: data=value
    fmt=st.selectbox("Download Format",["PNG","JPG","SVG"])
    name=st.text_input("File Name","my_qr")
    if st.button("Generate QR Code",type="primary"):
        if data.strip():
            try:
                qr=make(data)
                image=qr.make_image(fill_color=color,back_color=bg)
                st.image(image.get_image() if hasattr(image,"get_image") else image,use_container_width=True)
                buf=io.BytesIO()
                if fmt=="SVG":
                    qr.make_image(image_factory=SvgPathImage,fill_color=color,back_color=bg).save(buf)
                    mime,ext="image/svg+xml","svg"
                else:
                    image=image.convert("RGB")
                    image.save(buf,format="JPEG" if fmt=="JPG" else "PNG")
                    mime,ext=("image/jpeg","jpg") if fmt=="JPG" else ("image/png","png")
                st.download_button("Download QR",buf.getvalue(),f"{name}.{ext}",mime=mime)
                st.success("QR Code Generated Successfully")
            except Exception as e: st.error(str(e))
        else: st.warning("Please enter content.")

with tab2:
    st.subheader("Bulk QR Generator")
    entries=st.text_area("Enter one URL or text per line")
    if st.button("Generate All QR Codes"):
        lines=[x.strip() for x in entries.splitlines() if x.strip()]
        if lines:
            archive=io.BytesIO()
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
                for i,line in enumerate(lines,1):
                    qr=make(line)
                    image=qr.make_image(fill_color=color,back_color=bg).convert("RGB")
                    b=io.BytesIO()
                    image.save(b,format="PNG")
                    z.writestr(f"QR_{i}.png",b.getvalue())
            st.download_button("Download All ZIP",archive.getvalue(),"QR_Codes.zip","application/zip")
            st.success(f"{len(lines)} QR codes created.")

with tab3:
    st.markdown("""
    - Text: Message QR
    - Website: Website link QR
    - Image: Image URL QR
    - Video: Video URL QR
    - PDF: PDF link QR
    - Email, Phone, WhatsApp QR
    - Wi-Fi connection QR
    - Bulk QR generation

    **Important:** For images, videos and PDFs, use an online shareable URL. QR codes store the link, not the actual media file.
    """)
