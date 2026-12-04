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

st.set_page_config(page_title="Codenixia AI Business Assistant", page_icon="⚡", layout="wide")
init_db()

# --- ULTRA-PREMIUM OBSIDIAN & ELECTRIC CYAN-EMERALD SAAS UI ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Deep Obsidian Mesh Canvas */
    .stApp {
        background:
            radial-gradient(circle at 10% 10%, rgba(16, 185, 129, 0.14) 0%, transparent 40%),
            radial-gradient(circle at 90% 15%, rgba(6, 182, 212, 0.14) 0%, transparent 40%),
            radial-gradient(circle at 50% 90%, rgba(59, 130, 246, 0.10) 0%, transparent 50%),
            #060911;
        color: #F8FAFC !important;
    }

    h1, h2, h3, h4, p, label, .stMarkdown p, .stMarkdown li, span {
        color: #F8FAFC !important;
    }

    /* Sleek Dark Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B101D 0%, #070A13 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.18) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }

    /* Animated Live Status Dot */
    @keyframes pulse-glow {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
        70% { box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #34D399 !important;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 10px;
    }
    .status-dot {
        width: 8px;
        height: 8px;
        background-color: #10B981;
        border-radius: 50%;
        animation: pulse-glow 2s infinite;
    }

    /* Futuristic Glass Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.85) 100%);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-left: 4px solid #10B981;
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 22px;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        backdrop-filter: blur(16px);
    }
    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FFFFFF 0%, #67E8F9 55%, #34D399 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.03em;
        margin: 0;
    }
    .hero-sub {
        color: #94A3B8 !important;
        font-size: 0.96rem;
        margin-top: 6px;
    }

    /* Glowing KPI Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(15, 23, 42, 0.9) 0%, rgba(11, 16, 29, 0.95) 100%) !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-top: 3px solid #06B6D4 !important;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: rgba(16, 185, 129, 0.5) !important;
    }
    div[data-testid="stMetric"] label {
        color: #94A3B8 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    /* Cyber Pill Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: rgba(15, 23, 42, 0.9);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        padding: 10px 22px;
        color: #94A3B8 !important;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #94A3B8 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #059669 0%, #0284C7 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 15px rgba(6, 182, 212, 0.35);
    }
    .stTabs [aria-selected="true"] p {
        color: #FFFFFF !important;
    }

    /* Chat Message Glass Cards */
    div[data-testid="stChatMessage"] {
        background: rgba(15, 23, 42, 0.82) !important;
        border: 1px solid rgba(56, 189, 248, 0.18) !important;
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] div {
        color: #F1F5F9 !important;
    }

    /* Form Container */
    div[data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.22) !important;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
    }

    /* 100% High-Contrast Dark Inputs & Chat Box */
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] textarea,
    input, textarea, select,
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] > div {
        background-color: #0B1120 !important;
        color: #F8FAFC !important;
        caret-color: #38BDF8 !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-radius: 10px !important;
    }

    input::placeholder, textarea::placeholder {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
    }

    ul[data-baseweb="menu"], ul[data-baseweb="menu"] li {
        background-color: #0B1120 !important;
        color: #F8FAFC !important;
    }

    /* Glowing Primary Submit Button */
    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(90deg, #10B981 0%, #06B6D4 100%) !important;
        color: #041014 !important;
        border: none !important;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.6rem 1.4rem;
        box-shadow: 0 4px 18px rgba(16, 185, 129, 0.35);
        transition: all 0.2s ease;
    }
    div[data-testid="stFormSubmitButton"] > button p {
        color: #041014 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 24px rgba(6, 182, 212, 0.55);
    }

    /* Sleek Secondary & Quick-Prompt Buttons */
    .stButton > button {
        background: rgba(15, 23, 42, 0.9) !important;
        color: #E2E8F0 !important;
        border: 1px solid rgba(56, 189, 248, 0.3) !important;
        border-radius: 10px;
        font-weight: 500;
        padding: 0.45rem 1rem;
        transition: all 0.2s ease;
    }
    .stButton > button p {
        color: #E2E8F0 !important;
    }
    .stButton > button:hover {
        background: rgba(6, 182, 212, 0.15) !important;
        border-color: #38BDF8 !important;
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# --- COMMAND SIDEBAR ---
with st.sidebar:
    st.markdown("### ⚡ Codenixia Engine")
    st.caption("Autonomous AI Business Suite")
    st.divider()
    st.markdown("**Active Modules**")
    st.markdown("🟢 **RAG Engine:** Gemini 2.5 Flash")
    st.markdown("🟢 **Lead Scorer:** Intent & Priority AI")
    st.markdown("🟢 **Automation:** Gmail SMTP Relay")
    st.markdown("🟢 **Database:** SQLite CRM Store")
    st.divider()
    all_leads_sidebar = fetch_all_leads()
    st.metric("Live CRM Records", len(all_leads_sidebar))
    st.caption("Built for Codenixia AI Engineering")

# --- FUTURISTIC HERO HEADER ---
st.markdown("""
<div class="hero-banner">
    <div class="status-pill"><span class="status-dot"></span>SYSTEM ONLINE • AUTONOMOUS WORKFLOW ACTIVE</div>
    <div class="hero-title">Codenixia AI Business Automation Assistant</div>
    <div class="hero-sub">RAG Knowledge Engine • Real-Time Intent Detection • AI Lead Qualification • Live CRM Analytics</div>
</div>
""", unsafe_allow_html=True)

tab_chat, tab_lead, tab_admin = st.tabs([
    "💬 AI Business Assistant",
    "⚡ Lead Capture & Automation",
    "📊 Admin CRM & Analytics"
])

# --- TAB 1: SMART CHATBOT ---
with tab_chat:
    st.subheader("Interactive Knowledge & Sales Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Welcome to **Codenixia AI**! Ask me anything about our internships, full-stack & AI training programs, pricing, or custom enterprise automation."}
        ]

    # 1-Click Quick Prompt Pills
    q1, q2, q3, q4 = st.columns([1.2, 1.2, 1.2, 0.8])
    quick_prompt = None
    if q1.button("🚀 Internship Programs", use_container_width=True):
        quick_prompt = "Tell me about the AI & LLM Engineering Internship program, duration, and skills covered."
    if q2.button("💰 Courses & Pricing", use_container_width=True):
        quick_prompt = "What training programs do you offer and what are the fees?"
    if q3.button("🤖 Custom AI Automation", use_container_width=True):
        quick_prompt = "What custom AI automation solutions do you build for businesses?"
    if q4.button("🗑️ Reset Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Welcome to **Codenixia AI**! Ask me anything about our internships, full-stack & AI training programs, pricing, or custom enterprise automation."}
        ]
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"].replace("[SHOW_LEAD_FORM]", ""))

    user_input = st.chat_input("Ask a question about Codenixia programs, services, or pricing...")
    prompt = quick_prompt or user_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Synthesizing response from knowledge base..."):
                try:
                    raw_reply = generate_chat_response(st.session_state.messages[:-1], prompt)
                except Exception as e:
                    raw_reply = f"⚠️ Service Error: {str(e)}"
                
                show_cta = "[SHOW_LEAD_FORM]" in raw_reply
                clean_reply = raw_reply.replace("[SHOW_LEAD_FORM]", "").strip()
                st.markdown(clean_reply)
                if show_cta:
                    st.info("⚡ **High Intent Detected:** Switch to the **⚡ Lead Capture & Automation** tab above for an instant AI-personalized quote & priority callback!")
        st.session_state.messages.append({"role": "assistant", "content": raw_reply})
        if quick_prompt:
            st.rerun()

# --- TAB 2: LEAD CAPTURE & DUAL AUTOMATION ---
with tab_lead:
    st.subheader("Automated Lead Qualification & Instant Dispatch")
    with st.form("lead_capture_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *", placeholder="e.g., Rahul Sharma")
            email = st.text_input("Email Address *", placeholder="e.g., rahul@company.com")
        with col2:
            phone = st.text_input("Phone Number", placeholder="e.g., +91 98765 43210")
            interest = st.selectbox("Area of Interest", [
                "AI & LLM Engineering Internship",
                "Full-Stack Python & Cloud/DevOps Training",
                "Custom Business AI Automation",
                "General Inquiry"
            ])
        message = st.text_area("Project / Enrollment Requirements *", placeholder="Describe your goals, timeline, or business automation use case...")
        submitted = st.form_submit_button("⚡ Submit & Execute AI Workflow")

        if submitted:
            if not name or not email or not message:
                st.error("Please fill in all required fields (*).")
            else:
                with st.spinner("Running AI Lead Scoring, CRM Logging & SMTP Dispatch..."):
                    result = run_lead_automation_workflow(name, email, phone, interest, message)
                    if result["lead_score"] == "Hot" and os.environ.get("SENDER_EMAIL"):
                        send_automated_email(
                            os.environ["SENDER_EMAIL"],
                            f"🔥 HOT LEAD ALERT: {name} ({interest})",
                            f"New Hot Lead!\nName: {name}\nEmail: {email}\nPhone: {phone}\nSummary: {result['ai_summary']}"
                        )
                st.success("✅ Lead qualified, stored in CRM, and automated email dispatched!")
                with st.expander("🔍 View Live Automation Execution Trace", expanded=True):
                    st.write(f"**AI Lead Priority Score:** `{result['lead_score']}`")
                    st.write(f"**AI Intent Summary:** {result['ai_summary']}")
                    st.write(f"**Email Dispatch Status:** `{result['email_status']}`")
                    st.text_area("Personalized Email Dispatched:", result["email_preview"], height=120, disabled=True)

# --- TAB 3: ADVANCED ADMIN CRM & ANALYTICS ---
with tab_admin:
    st.subheader("Executive CRM Control Center & Live Telemetry")
    admin_pass = st.text_input("Admin Access Key", type="password", placeholder="Enter admin password")
    expected_pass = os.environ.get("ADMIN_PASSWORD", "admin123")

    if admin_pass == expected_pass:
        with st.expander("📄 Dynamic Knowledge Base Updater (Upload PDF)", expanded=False):
            uploaded_pdf = st.file_uploader("Upload Company Brochure, Pricing Sheet, or FAQ PDF", type=["pdf"])
            if uploaded_pdf is not None:
                with open("uploaded_docs.pdf", "wb") as f:
                    f.write(uploaded_pdf.getbuffer())
                st.success("✅ Knowledge Base updated! The AI Assistant will immediately answer queries from this PDF.")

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
            m1.metric("Total Captured Leads", total_leads)
            m2.metric("Hot Priority Leads 🔥", hot_leads)
            m3.metric("Automated Emails ✉️", len(df[df["Email Status"] == "Sent"]))
            m4.metric("Conversion Rate 📈", f"{conversion_rate}%")

            st.divider()

            c1, c2 = st.columns(2)
            with c1:
                score_counts = df["Lead Score"].value_counts().reset_index()
                score_counts.columns = ["Lead Score", "Count"]
                fig_pie = px.pie(
                    score_counts, names="Lead Score", values="Count", hole=0.55,
                    title="Lead Priority Distribution",
                    color="Lead Score",
                    color_discrete_map={"Hot": "#F43F5E", "Warm": "#F59E0B", "Cold": "#06B6D4"}
                )
                fig_pie.update_layout(
                    paper_bgcolor="rgba(15, 23, 42, 0.85)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC", size=14),
                    title_font=dict(color="#67E8F9", size=17),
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
                    color_discrete_sequence=["#10B981", "#06B6D4", "#3B82F6", "#8B5CF6"]
                )
                fig_bar.update_layout(
                    showlegend=False,
                    paper_bgcolor="rgba(15, 23, 42, 0.85)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F8FAFC", size=14),
                    title_font=dict(color="#67E8F9", size=17),
                    xaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#CBD5E1"), gridcolor="rgba(255,255,255,0.06)"),
                    yaxis=dict(title_font=dict(color="#F8FAFC"), tickfont=dict(color="#CBD5E1"), gridcolor="rgba(255,255,255,0.06)")
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme=None)

            st.divider()

            st.markdown("#### 🔍 Real-Time Lead Pipeline & Filters")
            f1, f2, f3 = st.columns([2, 1, 1])
            with f1:
                search_query = st.text_input("Search Leads", placeholder="Filter by Name, Email, or AI Summary...")
            with f2:
                score_filter = st.multiselect("Priority Score", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
            with f3:
                status_filter = st.multiselect("CRM Stage", ["Pending", "Contacted", "Converted", "Closed"], default=["Pending", "Contacted", "Converted", "Closed"])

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

            st.markdown("#### ⚡ Pipeline Actions")
            a1, a2, a3, a4 = st.columns([1, 1.5, 1, 1])
            with a1:
                selected_id = st.selectbox("Lead ID", df["ID"].tolist())
            with a2:
                new_crm_status = st.selectbox("New CRM Stage", ["Pending", "Contacted", "Converted", "Closed"])
            with a3:
                st.write("")
                st.write("")
                if st.button("💾 Save Stage", use_container_width=True):
                    update_follow_up_status(selected_id, new_crm_status)
                    st.success(f"Lead #{selected_id} moved to {new_crm_status}!")
                    st.rerun()
            with a4:
                st.write("")
                st.write("")
                if st.button("🗑️ Delete", use_container_width=True):
                    delete_lead_by_id(selected_id)
                    st.warning(f"Lead #{selected_id} removed.")
                    st.rerun()

            st.divider()
            csv = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Export CRM Report (CSV)", csv, "codenixia_crm_leads.csv", "text/csv")
        else:
            st.info("No leads captured yet. Submit a test inquiry in the 'Lead Capture & Automation' tab.")
    elif admin_pass:
        st.warning("Invalid admin password.")