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

# --- CUSTOM MODERN AI SAAS STYLING ---
st.markdown("""
<style>
    /* Main Gradient Background & Global Text Contrast */
    .stApp {
        background: radial-gradient(circle at 15% 15%, #1E1B4B 0%, #0B0F19 45%, #060913 100%);
        color: #F8FAFC !important;
    }

    h1, h2, h3, h4, p, label, .stMarkdown p, .stMarkdown li {
        color: #F8FAFC !important;
    }

    /* Hero Header Banner */
    .hero-banner {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(168, 85, 247, 0.12) 100%);
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 22px;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #818CF8, #C084FC, #38BDF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-sub {
        color: #CBD5E1 !important;
        font-size: 0.98rem;
        margin-top: 6px;
    }

    /* Glassmorphism Metric Cards */
    div[data-testid="stMetric"] {
        background: rgba(19, 26, 43, 0.85) !important;
        border: 1px solid rgba(129, 140, 248, 0.3) !important;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetric"] label, div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
    }

    /* Styled Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: rgba(19, 26, 43, 0.85);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        color: #E2E8F0 !important;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #E2E8F0 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #4F46E5, #7C3AED) !important;
        color: #FFFFFF !important;
    }
    .stTabs [aria-selected="true"] p {
        color: #FFFFFF !important;
    }

    /* Chat Messages Card Look */
    div[data-testid="stChatMessage"] {
        background: rgba(19, 26, 43, 0.88) !important;
        border: 1px solid rgba(129, 140, 248, 0.25) !important;
        border-radius: 14px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] div {
        color: #F8FAFC !important;
    }

    /* Form & Input Containers */
    div[data-testid="stForm"] {
        background: rgba(19, 26, 43, 0.85) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 16px;
        padding: 24px;
    }

    /* Dark Theme Fix for Chat Input, Text Inputs, Textareas & Selectboxes */
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] textarea,
    input, textarea, select,
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] > div {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        caret-color: #38BDF8 !important;
        border-color: rgba(129, 140, 248, 0.35) !important;
    }

    input::placeholder, textarea::placeholder {
        color: #94A3B8 !important;
        -webkit-text-fill-color: #94A3B8 !important;
    }

    ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
    }

    /* Primary Buttons */
    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.2rem;
        transition: all 0.2s ease;
    }
    .stButton > button p, div[data-testid="stFormSubmitButton"] > button p {
        color: #FFFFFF !important;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.45);
    }
</style>
""", unsafe_allow_html=True)

# --- HERO HEADER ---
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🤖 Codenixia AI Business Automation Assistant</div>
    <div class="hero-sub">RAG Knowledge Engine • Smart Intent Detection • Automated Lead Qualification • Live CRM Analytics</div>
</div>
""", unsafe_allow_html=True)

tab_chat, tab_lead, tab_admin = st.tabs([
    "💬 AI Business Assistant",
    "📝 Lead Capture & Callback",
    "📊 Admin CRM & Analytics"
])

# --- TAB 1: SMART CHATBOT ---
with tab_chat:
    st.subheader("Ask about our Programs, Services & Pricing")
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm the Codenixia AI Assistant. Ask me anything about our internships, training programs, or custom AI automation!"}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"].replace("[SHOW_LEAD_FORM]", ""))

    if prompt := st.chat_input("Type your question here..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing knowledge base..."):
                try:
                    raw_reply = generate_chat_response(st.session_state.messages[:-1], prompt)
                except Exception as e:
                    raw_reply = f"⚠️ AI Service Error: {str(e)}"
                
                show_cta = "[SHOW_LEAD_FORM]" in raw_reply
                clean_reply = raw_reply.replace("[SHOW_LEAD_FORM]", "").strip()
                st.markdown(clean_reply)
                if show_cta:
                    st.info("💡 **Ready to get started?** Switch to the **📝 Lead Capture & Callback** tab above for an instant AI-personalized quote and callback!")
        st.session_state.messages.append({"role": "assistant", "content": raw_reply})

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
        submitted = st.form_submit_button("Submit & Trigger Automation")

        if submitted:
            if not name or not email or not message:
                st.error("Please fill in all required fields (*).")
            else:
                with st.spinner("Running Multi-Step AI & Email Automation..."):
                    result = run_lead_automation_workflow(name, email, phone, interest, message)
                    if result["lead_score"] == "Hot" and os.environ.get("SENDER_EMAIL"):
                        send_automated_email(
                            os.environ["SENDER_EMAIL"],
                            f"🔥 HOT LEAD ALERT: {name} ({interest})",
                            f"New Hot Lead!\nName: {name}\nEmail: {email}\nPhone: {phone}\nSummary: {result['ai_summary']}"
                        )
                st.success("✅ Inquiry logged and automated workflows executed!")
                with st.expander("🔍 View Automation Execution Log", expanded=True):
                    st.write(f"**AI Lead Score:** `{result['lead_score']}`")
                    st.write(f"**Intent Summary:** {result['ai_summary']}")
                    st.write(f"**Client Email Status:** `{result['email_status']}`")
                    st.text_area("Generated Email Sent:", result["email_preview"], height=110, disabled=True)

# --- TAB 3: ADVANCED ADMIN CRM & ANALYTICS ---
with tab_admin:
    st.subheader("Admin CRM Control Center & Analytics")
    admin_pass = st.text_input("Enter Admin Password", type="password", placeholder="Default: admin123")
    expected_pass = os.environ.get("ADMIN_PASSWORD", "admin123")

    if admin_pass == expected_pass:
        with st.expander("📄 Update AI Knowledge Base (Upload Company PDF)", expanded=False):
            uploaded_pdf = st.file_uploader("Upload a PDF brochure or FAQ document", type=["pdf"])
            if uploaded_pdf is not None:
                with open("uploaded_docs.pdf", "wb") as f:
                    f.write(uploaded_pdf.getbuffer())
                st.success("✅ Knowledge Base updated! The AI Chatbot will now answer questions from this PDF.")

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
            m2.metric("Hot Leads 🔥", hot_leads)
            m3.metric("Emails Dispatched ✉️", len(df[df["Email Status"] == "Sent"]))
            m4.metric("Conversion Rate 📈", f"{conversion_rate}%")

            st.divider()

            c1, c2 = st.columns(2)
            with c1:
                score_counts = df["Lead Score"].value_counts().reset_index()
                score_counts.columns = ["Lead Score", "Count"]
                fig_pie = px.pie(
                    score_counts, names="Lead Score", values="Count", hole=0.5,
                    title="Lead Priority Distribution",
                    color="Lead Score",
                    color_discrete_map={"Hot": "#F43F5E", "Warm": "#F59E0B", "Cold": "#38BDF8"}
                )
                fig_pie.update_layout(
                    paper_bgcolor="rgba(19, 26, 43, 0.75)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC", size=14),
                    title_font=dict(color="#F8FAFC", size=18),
                    legend=dict(font=dict(color="#F8FAFC", size=13))
                )
                st.plotly_chart(fig_pie, use_container_width=True, theme=None)

            with c2:
                interest_counts = df["Interest"].value_counts().reset_index()
                interest_counts.columns = ["Interest", "Count"]
                fig_bar = px.bar(
                    interest_counts, x="Interest", y="Count",
                    title="Inquiries by Program / Service",
                    color="Interest",
                    color_discrete_sequence=["#818CF8", "#C084FC", "#38BDF8", "#34D399"]
                )
                fig_bar.update_layout(
                    showlegend=False,
                    paper_bgcolor="rgba(19, 26, 43, 0.75)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC", size=14),
                    title_font=dict(color="#F8FAFC", size=18),
                    xaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(255,255,255,0.08)"),
                    yaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(255,255,255,0.08)")
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme=None)

            st.divider()

            st.markdown("### 🔍 Lead Pipeline & Filters")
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

            st.markdown("### ⚡ Manage Lead Status")
            a1, a2, a3, a4 = st.columns([1, 1.5, 1, 1])
            with a1:
                selected_id = st.selectbox("Select Lead ID", df["ID"].tolist())
            with a2:
                new_crm_status = st.selectbox("Update CRM Status to", ["Pending", "Contacted", "Converted", "Closed"])
            with a3:
                st.write("")
                st.write("")
                if st.button("💾 Update Status", use_container_width=True):
                    update_follow_up_status(selected_id, new_crm_status)
                    st.success(f"Lead #{selected_id} updated to {new_crm_status}!")
                    st.rerun()
            with a4:
                st.write("")
                st.write("")
                if st.button("🗑️ Delete Lead", use_container_width=True):
                    delete_lead_by_id(selected_id)
                    st.warning(f"Lead #{selected_id} deleted.")
                    st.rerun()

            st.divider()
            csv = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Export Filtered Leads as CSV", csv, "codenixia_crm_leads.csv", "text/csv")
        else:
            st.info("No leads captured yet. Submit an entry in the 'Lead Capture & Callback' tab.")
    elif admin_pass:
        st.warning("Incorrect password.")