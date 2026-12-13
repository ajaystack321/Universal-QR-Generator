import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

def render_business_card():

    st.title("Business Card Studio")

    name = st.text_input("Full Name")
    designation = st.text_input("Designation")
    company = st.text_input("Company")
    phone = st.text_input("Phone")
    email = st.text_input("Email")
    website = st.text_input("Website")

    background = st.color_picker("Background", "#312E81")
    foreground = st.color_picker("Text Color", "#FFFFFF")

    if st.button("Generate Business Card"):

        image = Image.new("RGB", (1050, 600), background)
        draw = ImageDraw.Draw(image)

        font = ImageFont.load_default()

        draw.text((60, 80), name, fill=foreground, font=font)
        draw.text((60, 180), designation, fill=foreground, font=font)
        draw.text((60, 260), company, fill=foreground, font=font)
        draw.text((60, 370), phone, fill=foreground, font=font)
        draw.text((60, 420), email, fill=foreground, font=font)
        draw.text((60, 470), website, fill=foreground, font=font)

        st.image(image, use_container_width=True)

        output = BytesIO()
        image.save(output, format="PNG")

        st.download_button(
            "Download Business Card",
            output.getvalue(),
            "business_card.png",
            "image/png"
        )
