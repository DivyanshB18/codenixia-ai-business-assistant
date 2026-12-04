import os
import streamlit as st
import pandas as pd
import plotly.express as px
from database import init_db, fetch_all_leads, update_follow_up_status, delete_lead_by_id
from llm_service import generate_chat_response
from automation import run_lead_automation_workflow, send_automated_email

for key in ["GEMINI_API_KEY", "SENDER_EMAIL", "SENDER_APP_PASSWORD", "ADMIN_PASSWORD"]:
    if key in st.secrets:
        os.environ[key] = st.secrets[key]

st.set_page_config(page_title="Codenixia AI Business Assistant", page_icon="🤖", layout="wide")
init_db()

# --- WARM SAND & SAGE-TEAL SOBER UI STYLING ---
st.markdown("""
<style>
    /* Warm Sand-Beige Canvas for Clear Card Contrast */
    .stApp {
        background-color: #EAE7DF;
        color: #1F2421 !important;
    }

    h1, h2, h3, h4, p, label, .stMarkdown p, .stMarkdown li {
        color: #1F2421 !important;
    }

    /* Soft Sage-Tinted Header Banner */
    .hero-banner {
        background: linear-gradient(135deg, #DCE7E2 0%, #E7ECE9 100%);
        border: 1px solid #B7CCC2;
        border-left: 5px solid #2D5A4C;
        border-radius: 12px;
        padding: 22px 26px;
        margin-bottom: 20px;
        box-shadow: 0 2px 6px rgba(31, 36, 33, 0.05);
    }
    .hero-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1B3B32 !important;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .hero-sub {
        color: #42544D !important;
        font-size: 0.94rem;
        margin-top: 5px;
    }

    /* Elevated White Metric Cards with Sage Top Border */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D5D1C8 !important;
        border-top: 3px solid #2D5A4C !important;
        border-radius: 10px;
        padding: 14px 18px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #525B56 !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stMetricValue"] {
        color: #1B3B32 !important;
    }

    /* Tinted Tab Bar with Deep Sage Active Pill */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #DCD8CE;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #CBC6BA;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 7px;
        padding: 8px 18px;
        color: #3F4743 !important;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #3F4743 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2D5A4C !important;
        color: #FFFFFF !important;
    }
    .stTabs [aria-selected="true"] p {
        color: #FFFFFF !important;
        font-weight: 600;
    }

    /* Clean Chat Bubbles */
    div[data-testid="stChatMessage"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D5D1C8 !important;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
    }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] div {
        color: #1F2421 !important;
    }

    /* Clean Form Card */
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D5D1C8 !important;
        border-radius: 12px;
        padding: 22px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
    }

    /* Crisp Inputs & Chat Box */
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] textarea,
    input, textarea, select,
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #1F2421 !important;
        caret-color: #2D5A4C !important;
        border-color: #BDB8AC !important;
    }

    input::placeholder, textarea::placeholder {
        color: #78756E !important;
        -webkit-text-fill-color: #78756E !important;
    }

    ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {
        background-color: #FFFFFF !important;
        color: #1F2421 !important;
    }

    /* Deep Sage Primary Submit Button */
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #2D5A4C !important;
        color: #FFFFFF !important;
        border: 1px solid #2D5A4C !important;
        border-radius: 8px;
        font-weight: 500;
        padding: 0.5rem 1.2rem;
    }
    div[data-testid="stFormSubmitButton"] > button p {
        color: #FFFFFF !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #22453A !important;
    }

    /* Soft Tinted Secondary Buttons */
    .stButton > button {
        background-color: #F7F6F2 !important;
        color: #1B3B32 !important;
        border: 1px solid #B7CCC2 !important;
        border-radius: 8px;
        font-weight: 500;
        padding: 0.45rem 1rem;
    }
    .stButton > button p {
        color: #1B3B32 !important;
    }
    .stButton > button:hover {
        background-color: #DCE7E2 !important;
        border-color: #2D5A4C !important;
    }
</style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">Codenixia AI Business Assistant</div>
    <div class="hero-sub">RAG Knowledge Engine • Automated Lead Qualification • CRM & Analytics</div>
</div>
""", unsafe_allow_html=True)

tab_chat, tab_lead, tab_admin = st.tabs([
    "AI Assistant",
    "Lead Capture & Callback",
    "Admin CRM & Analytics"
])

# --- TAB 1: SMART CHATBOT ---
with tab_chat:
    st.subheader("Programs, Services & Pricing Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm the Codenixia AI Assistant. Ask me anything about our internships, training programs, or custom AI automation."}
        ]

    # Subtle Quick-Prompt Suggestions
    q1, q2, q3, q4 = st.columns([1.2, 1.2, 1.2, 0.8])
    quick_prompt = None
    if q1.button("Internship Details", use_container_width=True):
        quick_prompt = "Tell me about the AI & LLM Engineering Internship program."
    if q2.button("Training & Pricing", use_container_width=True):
        quick_prompt = "What training courses do you offer and what is the pricing?"
    if q3.button("Custom AI Services", use_container_width=True):
        quick_prompt = "What custom AI automation solutions do you build for businesses?"
    if q4.button("Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm the Codenixia AI Assistant. Ask me anything about our internships, training programs, or custom AI automation."}
        ]
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"].replace("[SHOW_LEAD_FORM]", ""))

    user_input = st.chat_input("Type your question here...")
    prompt = quick_prompt or user_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Checking knowledge base..."):
                try:
                    raw_reply = generate_chat_response(st.session_state.messages[:-1], prompt)
                except Exception as e:
                    raw_reply = f"Service Error: {str(e)}"
                
                show_cta = "[SHOW_LEAD_FORM]" in raw_reply
                clean_reply = raw_reply.replace("[SHOW_LEAD_FORM]", "").strip()
                st.markdown(clean_reply)
                if show_cta:
                    st.info("Ready to proceed? Switch to the **Lead Capture & Callback** tab above for a personalized quote and callback.")
        st.session_state.messages.append({"role": "assistant", "content": raw_reply})
        if quick_prompt:
            st.rerun()

# --- TAB 2: LEAD CAPTURE & DUAL AUTOMATION ---
with tab_lead:
    st.subheader("Request a Callback or Enrollment Details")
    with st.form("lead_capture_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *")
            email = st.text_input("Email Address *")
        with col2:
            phone = st.text_input("Phone Number")
            interest = st.selectbox("Area of Interest", [
                "AI & LLM Engineering Internship",
                "Full-Stack Python & Cloud/DevOps Training",
                "Custom Business AI Automation",
                "General Inquiry"
            ])
        message = st.text_area("How can we help you? *")
        submitted = st.form_submit_button("Submit Inquiry")

        if submitted:
            if not name or not email or not message:
                st.error("Please fill in all required fields (*).")
            else:
                with st.spinner("Processing inquiry and triggering email workflow..."):
                    result = run_lead_automation_workflow(name, email, phone, interest, message)
                    if result["lead_score"] == "Hot" and os.environ.get("SENDER_EMAIL"):
                        send_automated_email(
                            os.environ["SENDER_EMAIL"],
                            f"HOT LEAD ALERT: {name} ({interest})",
                            f"New Hot Lead!\nName: {name}\nEmail: {email}\nPhone: {phone}\nSummary: {result['ai_summary']}"
                        )
                st.success("Inquiry logged and automated email dispatched.")
                with st.expander("View Automation Execution Summary", expanded=True):
                    st.write(f"**AI Lead Score:** `{result['lead_score']}`")
                    st.write(f"**Intent Summary:** {result['ai_summary']}")
                    st.write(f"**Client Email Status:** `{result['email_status']}`")
                    st.text_area("Generated Email Sent:", result["email_preview"], height=110, disabled=True)

# --- TAB 3: ADVANCED ADMIN CRM & ANALYTICS ---
with tab_admin:
    st.subheader("Admin CRM & Analytics")
    admin_pass = st.text_input("Admin Password", type="password", placeholder="Enter password")
    expected_pass = os.environ.get("ADMIN_PASSWORD", "admin123")

    if admin_pass == expected_pass:
        with st.expander("Update Knowledge Base (Upload Company PDF)", expanded=False):
            uploaded_pdf = st.file_uploader("Upload a PDF brochure or FAQ document", type=["pdf"])
            if uploaded_pdf is not None:
                with open("uploaded_docs.pdf", "wb") as f:
                    f.write(uploaded_pdf.getbuffer())
                st.success("Knowledge Base updated. The assistant will now reference this document.")

        st.divider()

        leads = fetch_all_leads()
        if leads:
            columns = ["ID", "Name", "Email", "Phone", "Interest", "Message", "Lead Score", "AI Summary", "Email Status", "CRM Status", "Timestamp"]
            df = pd.DataFrame(leads, columns=columns)

            total_leads = len(df)
            hot_leads = len(df[df["Lead Score"] == "Hot"])
            converted_leads = len(df[df["CRM Status"] == "Converted"])
            conversion_rate = round((converted_leads / total_leads) * 100, 1) if total_leads > 0 else 0

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Leads", total_leads)
            m2.metric("Hot Leads", hot_leads)
            m3.metric("Emails Sent", len(df[df["Email Status"] == "Sent"]))
            m4.metric("Conversion Rate", f"{conversion_rate}%")

            st.divider()

            c1, c2 = st.columns(2)
            with c1:
                score_counts = df["Lead Score"].value_counts().reset_index()
                score_counts.columns = ["Lead Score", "Count"]
                fig_pie = px.pie(
                    score_counts, names="Lead Score", values="Count", hole=0.5,
                    title="Lead Priority Distribution",
                    color="Lead Score",
                    color_discrete_map={"Hot": "#B91C1C", "Warm": "#D97706", "Cold": "#2D5A4C"}
                )
                fig_pie.update_layout(
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(color="#1F2421", size=13),
                    title_font=dict(color="#1B3B32", size=16),
                    legend=dict(font=dict(color="#1F2421", size=12))
                )
                st.plotly_chart(fig_pie, use_container_width=True, theme=None)

            with c2:
                interest_counts = df["Interest"].value_counts().reset_index()
                interest_counts.columns = ["Interest", "Count"]
                fig_bar = px.bar(
                    interest_counts, x="Interest", y="Count",
                    title="Inquiries by Program / Service",
                    color="Interest",
                    color_discrete_sequence=["#2D5A4C", "#4A7C6D", "#739E91", "#9BBAB0"]
                )
                fig_bar.update_layout(
                    showlegend=False,
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(color="#1F2421", size=13),
                    title_font=dict(color="#1B3B32", size=16),
                    xaxis=dict(title_font=dict(color="#1F2421"), tickfont=dict(color="#3F4743"), gridcolor="#EAE7DF"),
                    yaxis=dict(title_font=dict(color="#1F2421"), tickfont=dict(color="#3F4743"), gridcolor="#EAE7DF")
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme=None)

            st.divider()

            st.markdown("#### Lead Pipeline & Filters")
            f1, f2, f3 = st.columns([2, 1, 1])
            with f1:
                search_query = st.text_input("Search by Name, Email, or Summary", placeholder="Type to search...")
            with f2:
                score_filter = st.multiselect("Filter by Score", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
            with f3:
                status_filter = st.multiselect("Filter by CRM Status", ["Pending", "Contacted", "Converted", "Closed"], default=["Pending", "Contacted", "Converted", "Closed"])

            filtered_df = df[
                (df["Lead Score"].isin(score_filter)) &
                (df["CRM Status"].isin(status_filter))
            ]
            if search_query:
                filtered_df = filtered_df[
                    filtered_df["Name"].str.contains(search_query, case=False, na=False) |
                    filtered_df["Email"].str.contains(search_query, case=False, na=False) |
                    filtered_df["AI Summary"].str.contains(search_query, case=False, na=False)
                ]

            st.dataframe(filtered_df, use_container_width=True, hide_index=True)

            st.markdown("#### Manage Lead Status")
            a1, a2, a3, a4 = st.columns([1, 1.5, 1, 1])
            with a1:
                selected_id = st.selectbox("Select Lead ID", df["ID"].tolist())
            with a2:
                new_crm_status = st.selectbox("Update CRM Status to", ["Pending", "Contacted", "Converted", "Closed"])
            with a3:
                st.write("")
                st.write("")
                if st.button("Update Status", use_container_width=True):
                    update_follow_up_status(selected_id, new_crm_status)
                    st.success(f"Lead #{selected_id} updated to {new_crm_status}.")
                    st.rerun()
            with a4:
                st.write("")
                st.write("")
                if st.button("Delete Lead", use_container_width=True):
                    delete_lead_by_id(selected_id)
                    st.warning(f"Lead #{selected_id} deleted.")
                    st.rerun()

            st.divider()
            csv = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button("Export Filtered Leads (CSV)", csv, "codenixia_crm_leads.csv", "text/csv")
        else:
            st.info("No leads captured yet. Submit an entry in the 'Lead Capture & Callback' tab.")
    elif admin_pass:
        st.warning("Incorrect password.")