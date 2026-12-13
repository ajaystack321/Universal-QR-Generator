import streamlit as st
import qrcode
import csv
from io import StringIO, BytesIO
import zipfile

def render_bulk_tools():

    st.title("Bulk Tools")
    st.write("Generate multiple QR codes from CSV data.")

    file = st.file_uploader("Upload CSV", type=["csv"])

    if file:

        try:
            content = file.getvalue().decode("utf-8-sig")
            rows = list(csv.DictReader(StringIO(content)))

            if not rows:
                st.warning("CSV file contains no data.")
                return

            column = st.selectbox(
                "Select data column",
                list(rows[0].keys())
            )

            if st.button("Generate Bulk QR Codes"):

                archive = BytesIO()
                count = 0

                with zipfile.ZipFile(
                    archive, "w",
                    zipfile.ZIP_DEFLATED
                ) as z:

                    for index, row in enumerate(rows, 1):

                        value = str(row.get(column, "")).strip()

                        if not value:
                            continue

                        image = qrcode.make(value)
                        output = BytesIO()
                        image.save(output, format="PNG")

                        z.writestr(
                            f"qr_{index}.png",
                            output.getvalue()
                        )

                        count += 1

                if count:
                    st.success(f"{count} QR codes generated.")

                    st.download_button(
                        "Download All QR Codes",
                        archive.getvalue(),
                        "bulk_qr_codes.zip",
                        "application/zip"
                    )
                else:
                    st.warning("No valid data found.")

        except Exception as error:
            st.error(f"Bulk Tools Error: {error}")
