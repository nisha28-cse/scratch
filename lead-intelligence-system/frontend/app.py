import streamlit as st
import pandas as pd
import requests
from dotenv import load_dotenv
import os

from frontend.utils import (
    get_leads, get_lead_details, update_lead, get_interactions, 
    add_interaction, get_competitors, add_competitor, delete_competitor, 
    get_keywords, add_keyword, delete_keyword, trigger_simulation, get_analytics
)

# Load environment configuration
load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# Set Page Config
st.set_page_config(
    page_title="LeadIntel AI - Social Lead CRM",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply premium Slate Dark Mode aesthetics using CSS Injection
st.markdown("""
<style>
    /* Premium accents */
    .stApp {
        background-color: #0f172a;
        color: #f1f5f9;
    }
    div[data-testid="stSidebar"] {
        background-color: #1e293b;
    }
    .metric-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    }
    .lead-card {
        background-color: #1e293b;
        border-left: 5px solid #6366f1;
        border-right: 1px solid #334155;
        border-top: 1px solid #334155;
        border-bottom: 1px solid #334155;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 15px;
    }
    .sentiment-pos {
        color: #10b981;
        font-weight: bold;
    }
    .sentiment-neg {
        color: #f43f5e;
        font-weight: bold;
    }
    .sentiment-neu {
        color: #94a3b8;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Helper to check backend health
def check_backend_online():
    try:
        response = requests.get(API_URL)
        return response.status_code == 200
    except Exception:
        return False

# Sidebar Info
st.sidebar.markdown("<h2 style='color:#6366f1;'>🎯 LeadIntel AI</h2>", unsafe_allow_html=True)
st.sidebar.caption("Social Media Lead Intelligence System")

# Backend Status check
backend_online = check_backend_online()
if backend_online:
    st.sidebar.success("● API Backend Online")
else:
    st.sidebar.error("● API Backend Offline")
    st.sidebar.warning("Please start the backend server using the run launcher: `python run.py`")

# Navigation Menu
page = st.sidebar.radio(
    "Navigation", 
    ["📊 Dashboard Overview", "💼 CRM Lead Board", "🕵️ Live Simulation Feed", "⚙️ Keyword & Competitor Settings"]
)

# Render Pages
if not backend_online:
    st.error("### ⚠️ Connection Lost to API Backend")
    st.info("The application requires the FastAPI backend to be running. Run `python run.py` in your terminal to start both frontend and backend concurrently.")
    st.stop()

if page == "📊 Dashboard Overview":
    st.title("📊 Lead Intelligence Analytics")
    st.write("Real-time NLP analysis of buying intent, competitor opportunities, and tech-stack requirements.")
    
    analytics = get_analytics()
    
    if analytics and analytics.get("total_leads", 0) > 0:
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <p style="color:#94a3b8; margin-bottom:5px; font-size:14px;">Total Discovered Leads</p>
                <h1 style="color:#6366f1; margin:0;">{analytics['total_leads']}</h1>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <p style="color:#94a3b8; margin-bottom:5px; font-size:14px;">Average Lead Score</p>
                <h1 style="color:#10b981; margin:0;">{analytics['avg_lead_score']}</h1>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            # Active pipeline leads (New, Contacted, In Progress)
            active_statuses = ["New", "Contacted", "In Progress"]
            active_count = sum(analytics['status_distribution'].get(st, 0) for st in active_statuses)
            st.markdown(f"""
            <div class="metric-card">
                <p style="color:#94a3b8; margin-bottom:5px; font-size:14px;">Active Sales Pipeline</p>
                <h1 style="color:#f59e0b; margin:0;">{active_count}</h1>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            # Win rate (Closed-Won / (Closed-Won + Closed-Lost))
            won = analytics['status_distribution'].get("Closed-Won", 0)
            lost = analytics['status_distribution'].get("Closed-Lost", 0)
            total_closed = won + lost
            win_rate = round((won / total_closed) * 100, 1) if total_closed > 0 else 0.0
            st.markdown(f"""
            <div class="metric-card">
                <p style="color:#94a3b8; margin-bottom:5px; font-size:14px;">Lead Win Rate</p>
                <h1 style="color:#ec4899; margin:0;">{win_rate}%</h1>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        
        # Charts Row
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("💼 Pipeline Status Distribution")
            status_df = pd.DataFrame(
                list(analytics["status_distribution"].items()), 
                columns=["Status", "Leads Count"]
            )
            st.bar_chart(status_df.set_index("Status"), color="#6366f1")
            
            st.subheader("💬 Sentiment Distribution")
            sentiment_df = pd.DataFrame(
                list(analytics["sentiment_distribution"].items()), 
                columns=["Sentiment", "Leads Count"]
            )
            # Order standard sentiment
            sentiment_df["Order"] = sentiment_df["Sentiment"].map({"Negative": 1, "Neutral": 2, "Positive": 3})
            sentiment_df = sentiment_df.sort_values("Order")
            st.bar_chart(sentiment_df.set_index("Sentiment")["Leads Count"], color="#10b981")
            
        with c2:
            st.subheader("💻 Extracted Technology Demand")
            st.caption("Explicit technologies matched by AI parsing the posts text")
            if analytics["tech_distribution"]:
                tech_df = pd.DataFrame(
                    list(analytics["tech_distribution"].items()),
                    columns=["Technology", "Mentions"]
                ).sort_values(by="Mentions", ascending=False)
                st.bar_chart(tech_df.set_index("Technology"), color="#ec4899")
            else:
                st.info("No technology stack data available yet. Run a crawler simulation to discover leads!")
                
    else:
        st.info("💡 **Welcome to LeadIntel AI!** No leads are in the database yet. Click on the **'Live Simulation Feed'** page in the left sidebar to run your first crawler simulation and discover opportunities.")


elif page == "💼 CRM Lead Board":
    st.title("💼 Lead Board & CRM Pipeline")
    
    # Filtering Section
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter Status", ["All", "New", "Contacted", "In Progress", "Closed-Won", "Closed-Lost"])
    with col2:
        score_filter = st.slider("Min Lead Score", 0, 100, 0)
    with col3:
        # Load unique tech list from backend leads
        tech_filter = st.text_input("Search Technology (e.g. Shopify, WordPress)")
        
    # Query API
    status_query = None if status_filter == "All" else status_filter
    tech_query = None if tech_filter.strip() == "" else tech_filter.strip()
    
    leads = get_leads(status=status_query, min_score=score_filter, tech=tech_query)
    
    # Layout with columns: Left column is Lead List, Right column is detail pane
    if leads:
        lead_list_col, lead_detail_col = st.columns([1.2, 1.8])
        
        with lead_list_col:
            st.subheader(f"Discovered Leads ({len(leads)})")
            
            selected_lead = None
            # Store selected lead id in session state
            if "selected_lead_id" not in st.session_state:
                st.session_state.selected_lead_id = leads[0]["id"]
                
            for idx, lead in enumerate(leads):
                lead_id = lead["id"]
                score = lead["lead_score"]
                status_label = lead["status"]
                sentiment = lead["sentiment"]
                
                sentiment_class = "sentiment-neu"
                if sentiment == "Positive":
                    sentiment_class = "sentiment-pos"
                elif sentiment == "Negative":
                    sentiment_class = "sentiment-neg"
                    
                selected_bg = "background-color: #2e3b52; border: 1px solid #6366f1;" if st.session_state.selected_lead_id == lead_id else ""
                
                # Card UI HTML
                st.markdown(f"""
                <div class="lead-card" style="{selected_bg}">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-weight:bold; color:#f1f5f9;">{lead['username']} ({lead['platform']})</span>
                        <span style="background-color:#1e1b4b; border: 1px solid #4338ca; color:#a5b4fc; padding: 2px 8px; border-radius:12px; font-size:12px;">Score: {score}</span>
                    </div>
                    <div style="font-size:13px; color:#94a3b8; margin: 8px 0;">{lead['post_text'][:75]}...</div>
                    <div style="display:flex; justify-content:space-between; font-size:12px;">
                        <span>Tech: <strong style="color:#ec4899;">{lead['tech_stack']}</strong></span>
                        <span>Sentiment: <span class="{sentiment_class}">{sentiment}</span></span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("Manage Lead", key=f"sel_{lead_id}"):
                    st.session_state.selected_lead_id = lead_id
                    st.rerun()
                    
        with lead_detail_col:
            st.subheader("📋 CRM Profile & AI Insights")
            
            lead_details = get_lead_details(st.session_state.selected_lead_id)
            if lead_details:
                # Top Lead Details Card
                st.info(f"**Lead Source:** {lead_details['platform']} | **User Handle:** {lead_details['username']}")
                st.markdown("### 💬 Original Social Post")
                st.markdown(f"*{lead_details['post_text']}*")
                
                # AI Metric columns
                mc1, mc2, mc3 = st.columns(3)
                with mc1:
                    st.metric("Conversion Probability", f"{round(lead_details['conversion_probability'] * 100, 1)}%")
                with mc2:
                    st.metric("Sentiment", lead_details["sentiment"])
                with mc3:
                    st.metric("Detected Location", lead_details["location"])
                    
                st.markdown("---")
                
                # Actions Panel
                st.markdown("### 🛠️ Sales CRM Actions")
                
                col_status, col_notes = st.columns([1, 2])
                with col_status:
                    new_status = st.selectbox(
                        "Update Pipeline Status", 
                        ["New", "Contacted", "In Progress", "Closed-Won", "Closed-Lost"],
                        index=["New", "Contacted", "In Progress", "Closed-Won", "Closed-Lost"].index(lead_details["status"])
                    )
                with col_notes:
                    new_notes = st.text_area("Client Notes / Project Details", value=lead_details["notes"], height=70)
                    
                if st.button("Save CRM Profile"):
                    update_lead(lead_details["id"], status=new_status, notes=new_notes)
                    st.success("CRM profile saved successfully.")
                    st.rerun()
                
                st.markdown("---")
                st.markdown("### 📜 Action Logs & Interaction History")
                
                # Add Interaction Form
                with st.expander("➕ Log New Sales Contact / Interaction"):
                    with st.form("interaction_form"):
                        int_type = st.selectbox("Contact Method", ["Email", "Twitter DM", "Reddit DM", "Call", "Proposal Sent"])
                        int_details = st.text_area("Conversation Summary / Proposal Details")
                        submit = st.form_submit_button("Record Action")
                        if submit:
                            if int_details.strip():
                                add_interaction(lead_details["id"], int_type, int_details)
                                st.success("Interaction logged.")
                                st.rerun()
                            else:
                                st.warning("Please fill in contact details.")
                                
                # Print interaction history
                interactions = get_interactions(lead_details["id"])
                if interactions:
                    for i in interactions:
                        date_str = datetime.datetime.fromisoformat(i["created_at"].replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
                        st.markdown(f"**[{date_str}] {i['type']}** - {i['details']}")
                else:
                    st.caption("No sales interaction recorded yet.")
                    
    else:
        st.info("No leads match your selected filters. Reset them to see more leads.")


elif page == "🕵️ Live Simulation Feed":
    st.title("🕵️ Social Media Crawler Ingestion Simulator")
    st.write("This tool simulates real-time crawling of Twitter, Reddit, and Facebook. It filters posts using our Intent Classifier (ML), extracts tech stacks (NLP), and loads predictions.")
    
    st.markdown("---")
    
    st.subheader("🚀 Configure Crawler Ingestion Scan")
    
    col_slide, col_btn = st.columns([2, 1])
    with col_slide:
        scan_size = st.slider("Number of public social media posts to scrape/ingest", 5, 20, 10)
    with col_btn:
        st.write("") # Spacer
        st.write("") # Spacer
        run_crawl = st.button("Launch Scraping Scan", type="primary")
        
    if run_crawl:
        st.info("Initializing crawlers...")
        with st.spinner("Scraping and analyzing text..."):
            results = trigger_simulation(scan_size)
            
            if results:
                st.success(f"Crawler run complete. Scanned {results['processed_count']} posts. Discovered and saved **{results['saved_leads_count']} qualified leads** to database!")
                
                # Show logs of crawler runs
                st.subheader("📋 Scraping Logs & AI Intent Prediction")
                
                for post in results["processed_posts"]:
                    intent_score = post["intent_score"]
                    color = "#10b981" if post["is_lead"] else "#94a3b8"
                    
                    st.markdown(f"""
                    <div style="background-color:#1e293b; padding:10px; border-radius:5px; border-left:4px solid {color}; margin-bottom:10px;">
                        <strong>Platform:</strong> {post['platform']} | <strong>User:</strong> {post['username']}<br/>
                        <strong>Post Content:</strong> <em>"{post['text']}"</em><br/>
                        <strong>Intent Score:</strong> <span style="color:{color}; font-weight:bold;">{intent_score}</span> | 
                        <strong>Lead Qualified:</strong> {"✅ Yes (Stored)" if post['is_lead'] else "❌ No (Discarded)"} | 
                        <strong>Competitor Mentioned:</strong> {"⚠️ Yes" if post['mentions_competitor'] else "No"}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.error("Error triggering lead crawler simulation.")


elif page == "⚙️ Keyword & Competitor Settings":
    st.title("⚙️ Lead Intelligence Configurations")
    st.write("Manage the keywords you search for, and the competitors you want to monitor for opportunity poaching.")
    
    st.markdown("---")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("🔍 Monitored Search Keywords")
        st.caption("Keywords monitored in social feeds (e.g. 'web design', 'looking for web dev')")
        
        # Form to add keyword
        with st.form("add_kw_form"):
            new_kw = st.text_input("Add Keyword")
            kw_submit = st.form_submit_button("Add Keyword")
            if kw_submit and new_kw.strip():
                add_keyword(new_kw.strip())
                st.success(f"Keyword '{new_kw}' added.")
                st.rerun()
                
        # List active keywords
        keywords = get_keywords()
        if keywords:
            for kw in keywords:
                col_k, col_d = st.columns([3, 1])
                with col_k:
                    st.markdown(f"● **{kw['keyword']}**")
                with col_d:
                    if st.button("Delete", key=f"del_kw_{kw['id']}"):
                        delete_keyword(kw["id"])
                        st.rerun()
        else:
            st.caption("No keywords registered.")
            
    with c2:
        st.subheader("🏢 Monitored Competitors")
        st.caption("Competitor brands to monitor (negative feedback mentions represent prime opportunities)")
        
        # Form to add competitor
        with st.form("add_comp_form"):
            comp_name = st.text_input("Competitor Company Name")
            comp_handle = st.text_input("Competitor Social Handle (optional)")
            comp_submit = st.form_submit_button("Add Competitor")
            if comp_submit and comp_name.strip():
                add_competitor(comp_name.strip(), comp_handle.strip())
                st.success(f"Competitor '{comp_name}' added.")
                st.rerun()
                
        # List competitors
        competitors = get_competitors()
        if competitors:
            for comp in competitors:
                col_c, col_d = st.columns([3, 1])
                with col_c:
                    handle_str = f" ({comp['social_handle']})" if comp["social_handle"] else ""
                    st.markdown(f"● **{comp['name']}**{handle_str}")
                with col_d:
                    if st.button("Delete", key=f"del_comp_{comp['id']}"):
                        delete_competitor(comp["id"])
                        st.rerun()
        else:
            st.caption("No competitors registered.")
