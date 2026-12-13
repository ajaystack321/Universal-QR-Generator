import streamlit as st
from PIL import Image
from io import BytesIO

def render_image_studio():

    st.title("Image Studio Pro")
    st.write("Upload, edit, resize and convert images.")

    uploaded = st.file_uploader(
        "Upload Image",
        type=["png", "jpg", "jpeg", "webp", "bmp"]
    )

    if uploaded is None:
        st.info("Upload an image to start editing.")
        return

    try:
        image = Image.open(uploaded).convert("RGB")

        st.subheader("Original Image")
        st.image(image, use_container_width=True)

        st.write(f"Original Size: {image.width} x {image.height}")

        st.markdown("---")
        st.subheader("Image Editing")

        col1, col2 = st.columns(2)

        with col1:
            new_width = st.number_input(
                "Width",
                min_value=1,
                max_value=10000,
                value=image.width
            )

        with col2:
            new_height = st.number_input(
                "Height",
                min_value=1,
                max_value=10000,
                value=image.height
            )

        keep_ratio = st.checkbox(
            "Maintain Aspect Ratio",
            value=True
        )

        output_format = st.selectbox(
            "Output Format",
            ["PNG", "JPEG", "WEBP"]
        )

        if st.button("Process Image", type="primary"):

            if keep_ratio:
                ratio = image.width / image.height
                if new_width / new_height > ratio:
                    new_width = int(new_height * ratio)
                else:
                    new_height = int(new_width / ratio)

            processed = image.resize(
                (int(new_width), int(new_height)),
                Image.Resampling.LANCZOS
            )

            buffer = BytesIO()

            processed.save(
                buffer,
                format=output_format
            )

            st.session_state["processed_image"] = buffer.getvalue()
            st.session_state["processed_format"] = output_format

            st.success("Image processed successfully!")

        if "processed_image" in st.session_state:

            st.subheader("Processed Image")

            result = Image.open(
                BytesIO(st.session_state["processed_image"])
            )

            st.image(result, use_container_width=True)

            fmt = st.session_state["processed_format"]

            st.download_button(
                "Download Processed Image",
                data=st.session_state["processed_image"],
                file_name=f"creative_studio_image.{fmt.lower()}",
                mime=f"image/{fmt.lower()}"
            )

    except Exception as error:
        st.error(f"Image Studio Error: {error}")
