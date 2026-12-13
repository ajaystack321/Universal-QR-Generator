import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

def render_logo_maker():

    st.title("🎨 Logo Maker Pro")
    st.write("Create and download your own custom logos.")

    st.markdown("---")

    logo_name = st.text_input(
        "Logo Name",
        value="Creative Studio"
    )

    tagline = st.text_input(
        "Tagline",
        value="Create Something Amazing"
    )

    col1, col2 = st.columns(2)

    with col1:
        bg_color = st.color_picker(
            "Background Color",
            "#312E81"
        )

    with col2:
        text_color = st.color_picker(
            "Text Color",
            "#FFFFFF"
        )

    size = st.selectbox(
        "Logo Size",
        ["512x512", "1024x1024", "2048x2048"]
    )

    if st.button("Generate Logo", type="primary"):

        width, height = map(int, size.split("x"))

        image = Image.new(
            "RGB",
            (width, height),
            bg_color
        )

        draw = ImageDraw.Draw(image)

        try:
            font = ImageFont.truetype(
                "arial.ttf",
                width // 12
            )
        except OSError:
            font = ImageFont.load_default()

        try:
            tagline_font = ImageFont.truetype(
                "arial.ttf",
                width // 30
            )
        except OSError:
            tagline_font = ImageFont.load_default()

        bbox = draw.textbbox(
            (0, 0),
            logo_name,
            font=font
        )

        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (width - text_width) // 2
        y = (height - text_height) // 2

        draw.text(
            (x, y),
            logo_name,
            fill=text_color,
            font=font
        )

        if tagline:
            tag_bbox = draw.textbbox(
                (0, 0),
                tagline,
                font=tagline_font
            )

            tag_width = tag_bbox[2] - tag_bbox[0]

            draw.text(
                ((width - tag_width) // 2, y + text_height + 30),
                tagline,
                fill=text_color,
                font=tagline_font
            )

        st.success("Logo generated successfully!")

        st.image(image, use_container_width=True)

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        st.download_button(
            "Download Logo PNG",
            data=buffer.getvalue(),
            file_name="creative_studio_logo.png",
            mime="image/png"
        )
