import streamlit as st
import sqlite3
from pathlib import Path

def render_admin_panel(db_path="qr_studio.db"):

    st.title("Creative Studio Admin Panel")

    if not Path(db_path).is_file():
        st.error("Database not found.")
        return

    try:
        uri = Path(db_path).resolve().as_uri() + "?mode=ro"

        with sqlite3.connect(uri, uri=True) as db:

            users = db.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            qr_count = db.execute(
                "SELECT COUNT(*) FROM qrs"
            ).fetchone()[0]

            recent = db.execute("""
                SELECT username, name, kind, created
                FROM qrs
                ORDER BY id DESC
                LIMIT 20
            """).fetchall()

        st.subheader("System Overview")

        a, b = st.columns(2)

        a.metric("Registered Users", users)
        b.metric("Total QR Codes", qr_count)

        st.subheader("Recent QR Activity")

        if recent:
            st.dataframe(
                recent,
                column_config={
                    0: "Username",
                    1: "QR Name",
                    2: "Category",
                    3: "Created"
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No QR activity found.")

        st.caption(
            "Read-only admin dashboard. "
            "No database records are modified."
        )

    except sqlite3.Error as error:
        st.error(f"Admin Database Error: {error}")
