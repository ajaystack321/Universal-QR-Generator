import streamlit as st
import barcode
from barcode.writer import ImageWriter
from io import BytesIO

def render_barcode_generator():

    st.title("Barcode Generator")

    value = st.text_input("Enter barcode value")

    barcode_type = st.selectbox(
        "Barcode Type",
        ["code128", "ean13"]
    )

    if st.button("Generate Barcode"):

        if not value.strip():
            st.warning("Enter a barcode value.")
            return

        try:
            output = BytesIO()

            code = barcode.get(
                barcode_type,
                value.strip(),
                writer=ImageWriter()
            )

            code.write(output)

            data = output.getvalue()

            st.image(data, caption="Generated Barcode")

            st.download_button(
                "Download Barcode",
                data,
                "barcode.png",
                "image/png"
            )

        except Exception as error:
            st.error(f"Barcode error: {error}")
