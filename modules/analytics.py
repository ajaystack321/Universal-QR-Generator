import streamlit as st
import sqlite3
from pathlib import Path

def render_analytics(db_path="qr_studio.db"):

    st.title("Creative Studio Analytics")

    if not Path(db_path).is_file():
        st.error("Database not found.")
        return

    try:
        uri = Path(db_path).resolve().as_uri() + "?mode=ro"

        with sqlite3.connect(uri, uri=True) as db:

            users = db.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            total_qr = db.execute(
                "SELECT COUNT(*) FROM qrs"
            ).fetchone()[0]

            categories = db.execute(
                "SELECT COUNT(DISTINCT kind) FROM qrs"
            ).fetchone()[0]

            activity = db.execute("""
                SELECT kind, COUNT(*)
                FROM qrs
                GROUP BY kind
                ORDER BY COUNT(*) DESC
            """).fetchall()

        a, b, c = st.columns(3)

        a.metric("Registered Users", users)
        b.metric("Total QR Codes", total_qr)
        c.metric("QR Categories", categories)

        st.subheader("QR Category Statistics")

        if activity:
            st.dataframe(
                activity,
                column_config={
                    0: "Category",
                    1: "Total QR Codes"
                },
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No QR activity available.")

    except sqlite3.Error as error:
        st.error(f"Analytics Database Error: {error}")
