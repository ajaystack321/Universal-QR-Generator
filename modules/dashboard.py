import streamlit as st
import sqlite3
from pathlib import Path

def render_dashboard(username, db_path="qr_studio.db"):

    st.markdown("""
    <div style="
        background:linear-gradient(120deg,#312e81,#7c3aed,#0891b2);
        padding:30px;border-radius:20px;color:white;
        margin-bottom:25px;">
        <h1 style="color:white;">Creative Studio Pro</h1>
        <p>Your all-in-one creative workspace.</p>
    </div>
    """, unsafe_allow_html=True)

    if not Path(db_path).is_file():
        st.error("Database not found.")
        return

    try:
        with sqlite3.connect(db_path) as db:
            users = db.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            total_qr = db.execute(
                "SELECT COUNT(*) FROM qrs WHERE username=?",
                (username,)
            ).fetchone()[0]

            categories = db.execute(
                "SELECT COUNT(DISTINCT kind) FROM qrs WHERE username=?",
                (username,)
            ).fetchone()[0]

            recent = db.execute("""
                SELECT name, kind, created
                FROM qrs
                WHERE username=?
                ORDER BY id DESC LIMIT 10
            """, (username,)).fetchall()

        a, b, c = st.columns(3)

        a.metric("Your QR Codes", total_qr)
        b.metric("QR Categories", categories)
        c.metric("Registered Users", users)

        st.markdown("### Recent QR Activity")

        if recent:
            st.dataframe(
                recent,
                column_config={
                    0: "Name",
                    1: "Category",
                    2: "Created"
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No QR codes created yet.")

        st.markdown("### Creative Studio Modules")

        modules = [
            ("✨", "QR Studio Pro"),
            ("🎨", "Logo Maker"),
            ("🖼️", "Image Studio"),
            ("📄", "PDF Studio"),
            ("▥", "Barcode Generator"),
            ("💳", "Business Card Studio"),
            ("📦", "Bulk Tools"),
            ("📊", "Analytics"),
            ("⚙️", "Admin Panel")
        ]

        columns = st.columns(3)

        for i, (icon, name) in enumerate(modules):
            with columns[i % 3]:
                st.markdown(
                    f"""
                    <div style="
                        background:white;
                        padding:18px;
                        border:1px solid #ddd6fe;
                        border-radius:14px;
                        margin-bottom:12px;">
                        <h3>{icon}</h3>
                        <b>{name}</b>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    except sqlite3.Error as error:
        st.error(f"Dashboard database error: {error}")
