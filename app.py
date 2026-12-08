import streamlit as st
import requests

st.set_page_config(page_title="BBMP Admin", layout="centered")
DB_URL ="https://bbmp-pothole-app-default-rtdb.asia-southeast1.firebasedatabase.app"
EMAIL_ID = "sandhya.kushi2008@gmail.com"

st.title("👨‍💼 BBMP Admin Login")
pin = st.text_input("Enter PIN 1234", type="password")

if "login" not in st.session_state:
    st.session_state.login = False

if st.button("LOGIN"):
    if pin == "1234":
        st.session_state.login = True
        st.success("✅ Login Success")
        st.rerun()
    else:
        st.error("Wrong PIN")

if st.session_state.login:
    st.title("🚧 BBMP Dashboard")
    if st.button("LOGOUT"):
        st.session_state.login = False
        st.rerun()
    filter_status = st.selectbox("Filter", ["All", "Pending", "In Progress", "Completed"])
    try:
        r = requests.get(f"{DB_URL}/complaints.json")
        all_data = r.json() or {}
    except:
        all_data = {}
    if not all_data:
        st.info("No Complaints")
    else:
        for cid, c in all_data.items():
            if filter_status != "All" and c.get("status") != filter_status:
                continue
            st.markdown("---")
            st.subheader(f"ID: {c.get('id')} - {c.get('status')}")
            if c.get("photo"):
                st.image(c.get("photo"), use_container_width=True)
            st.write(f"**Area / GPS:** {c.get('area')}")
            st.write(f"**Length:** {c.get('length')} m | **Depth:** {c.get('depth')} cm")
            st.write(f"**Quality:** {c.get('quality')}% | **Verdict:** {c.get('verdict')}")
            st.write(f"**Time:** {c.get('time')}")
            st.markdown(f"[🗺️ Google Map]({c.get('mapLink')})")
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Pending", key=f"p{cid}"):
                    requests.put(f"{DB_URL}/complaints/{cid}/status.json", json="Pending")
                    st.rerun()
            with col2:
                if st.button("In Progress", key=f"i{cid}"):
                    requests.put(f"{DB_URL}/complaints/{cid}/status.json", json="In Progress")
                    st.rerun()
            with col3:
                if st.button("✅ Completed", key=f"c{cid}"):
                    requests.put(f"{DB_URL}/complaints/{cid}/status.json", json="Completed")
                    try:
                        requests.post(f"https://formsubmit.co/ajax/{EMAIL_ID}", json={"_subject": f"BBMP Update {cid}", "message": f"ID: {cid}\nStatus: Completed"})
                    except: pass
                    st.rerun()