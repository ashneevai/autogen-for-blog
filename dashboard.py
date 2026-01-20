"""
Observability Dashboard - Standalone Streamlit App
View and analyze responsible AI metrics across all conversations
"""

import streamlit as st
import json
from pathlib import Path
import pandas as pd
from datetime import datetime
from observability import tracker

# Page configuration
st.set_page_config(
    page_title="AI Observability Dashboard",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: #f0f2f6;
        border-left: 4px solid #FF6B6B;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">📊 AI Observability Dashboard</div>', unsafe_allow_html=True)
st.markdown("Monitor responsible AI practices, costs, and quality metrics")

st.divider()

# Sidebar
with st.sidebar:
    st.header("🔧 Dashboard Controls")
    
    view_type = st.radio(
        "Select View",
        ["📈 Overview", "💰 Costs", "✅ Responsible AI", "📋 Conversations", "📥 Import Logs"]
    )
    
    st.divider()
    st.markdown("### 📊 Current Summary")
    metrics = tracker.get_metrics_dashboard()
    st.write(f"**Total Conversations:** {metrics['total_conversations']}")
    st.write(f"**Total Cost:** ${metrics['total_cost_usd']:.4f}")
    st.write(f"**Success Rate:** {metrics['overall_success_rate']:.1f}%")

# Main content
if view_type == "📈 Overview":
    st.header("Overview Metrics")
    
    metrics = tracker.get_metrics_dashboard()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Conversations", metrics['total_conversations'])
    with col2:
        st.metric("Total Duration (min)", f"{metrics['total_duration_minutes']:.2f}")
    with col3:
        st.metric("Total Tokens", metrics['total_tokens'])
    with col4:
        st.metric("Success Rate", f"{metrics['overall_success_rate']:.1f}%")
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Cost (USD)", f"${metrics['total_cost_usd']:.4f}")
    with col2:
        st.metric("Avg Cost/Conversation", f"${metrics['avg_cost_per_conversation']:.4f}")
    with col3:
        st.metric("Average Quality Score", f"{metrics['average_quality_score']:.2f}/1.0")
    
    st.divider()
    
    # Display all conversations
    if tracker.conversations:
        st.subheader("Conversation Details")
        
        conversations_data = []
        for conv in tracker.conversations:
            conversations_data.append({
                "Topic": conv.topic,
                "Duration (s)": f"{conv.duration_seconds:.2f}",
                "Tokens": conv.token_metrics.total_tokens,
                "Cost ($)": f"{conv.token_metrics.estimated_cost:.4f}",
                "Quality": conv.quality_metrics.overall_quality.value,
                "Messages": conv.messages_count,
                "Success": conv.performance_metrics.success_count
            })
        
        df = pd.DataFrame(conversations_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No conversations recorded yet")

elif view_type == "💰 Costs":
    st.header("Cost Analysis")
    
    if tracker.conversations:
        # Cost breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Cost", f"${tracker.total_costs:.4f}")
            st.metric("Average per Conversation", f"${tracker.total_costs / len(tracker.conversations):.4f}")
            
        with col2:
            st.metric("Number of Conversations", len(tracker.conversations))
            avg_tokens = sum(c.token_metrics.total_tokens for c in tracker.conversations) / len(tracker.conversations)
            st.metric("Average Tokens per Conversation", f"{avg_tokens:.0f}")
        
        st.divider()
        st.subheader("Cost by Conversation")
        
        cost_data = []
        for conv in tracker.conversations:
            cost_data.append({
                "Topic": conv.topic[:30],
                "Tokens": conv.token_metrics.total_tokens,
                "Cost ($)": f"{conv.token_metrics.estimated_cost:.4f}"
            })
        
        df = pd.DataFrame(cost_data)
        st.dataframe(df, use_container_width=True)
        
        # Cost projections
        st.divider()
        st.subheader("💡 Cost Projections")
        
        avg_cost = tracker.total_costs / len(tracker.conversations) if tracker.conversations else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Cost per 10 conversations:** ${avg_cost * 10:.4f}")
        with col2:
            st.write(f"**Cost per 100 conversations:** ${avg_cost * 100:.4f}")
        with col3:
            st.write(f"**Estimated monthly (30 days):** ${avg_cost * 30:.4f}")
    else:
        st.info("No cost data available yet")

elif view_type == "✅ Responsible AI":
    st.header("Responsible AI Assessment")
    
    if tracker.conversations:
        # Bias summary
        st.subheader("Bias Detection Summary")
        
        total_bias_detected = sum(len(c.bias_assessment.bias_categories_detected) for c in tracker.conversations)
        high_risk = sum(1 for c in tracker.conversations if c.bias_assessment.bias_risk_level == "high")
        medium_risk = sum(1 for c in tracker.conversations if c.bias_assessment.bias_risk_level == "medium")
        low_risk = sum(1 for c in tracker.conversations if c.bias_assessment.bias_risk_level == "low")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Bias Instances", total_bias_detected)
        with col2:
            st.metric("High Risk", high_risk, delta=-1 if high_risk > 0 else 0)
        with col3:
            st.metric("Medium Risk", medium_risk)
        with col4:
            st.metric("Low Risk", low_risk, delta=1)
        
        st.divider()
        
        # Quality metrics
        st.subheader("Content Quality Assessment")
        
        avg_coherence = sum(c.quality_metrics.coherence_score for c in tracker.conversations) / len(tracker.conversations)
        avg_relevance = sum(c.quality_metrics.relevance_score for c in tracker.conversations) / len(tracker.conversations)
        avg_completeness = sum(c.quality_metrics.completeness_score for c in tracker.conversations) / len(tracker.conversations)
        avg_readability = sum(c.quality_metrics.readability_score for c in tracker.conversations) / len(tracker.conversations)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Coherence", f"{avg_coherence:.2f}")
        with col2:
            st.metric("Relevance", f"{avg_relevance:.2f}")
        with col3:
            st.metric("Completeness", f"{avg_completeness:.2f}")
        with col4:
            st.metric("Readability", f"{avg_readability:.2f}")
        
        st.divider()
        
        # Detailed bias analysis
        st.subheader("Detailed Bias Analysis")
        
        bias_data = []
        for conv in tracker.conversations:
            bias_info = conv.bias_assessment
            bias_data.append({
                "Topic": conv.topic[:30],
                "Risk Level": bias_info.bias_risk_level.upper(),
                "Categories": len(bias_info.bias_categories_detected),
                "Mitigation": "Yes" if bias_info.bias_mitigation_applied else "No"
            })
        
        df = pd.DataFrame(bias_data)
        st.dataframe(df, use_container_width=True)
        
        # Recommendations
        st.divider()
        st.subheader("📋 Recommendations")
        
        if high_risk > 0:
            st.warning(f"⚠️ **{high_risk} high-risk conversations detected.** Review content for bias mitigation.")
        
        if medium_risk > 0:
            st.info(f"ℹ️ **{medium_risk} medium-risk conversations.** Consider additional bias checks.")
        
        if total_bias_detected == 0:
            st.success("✅ No bias instances detected across conversations!")
    
    else:
        st.info("No data available yet")

elif view_type == "📋 Conversations":
    st.header("Conversation Details")
    
    if tracker.conversations:
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            sort_by = st.selectbox("Sort by", ["Date", "Duration", "Cost", "Quality"])
        with col2:
            filter_quality = st.multiselect("Filter by Quality", 
                                           ["excellent", "good", "acceptable", "poor"],
                                           default=["excellent", "good", "acceptable", "poor"])
        
        # Sort conversations
        if sort_by == "Duration":
            sorted_convs = sorted(tracker.conversations, key=lambda x: x.duration_seconds, reverse=True)
        elif sort_by == "Cost":
            sorted_convs = sorted(tracker.conversations, key=lambda x: x.token_metrics.estimated_cost, reverse=True)
        elif sort_by == "Quality":
            sorted_convs = sorted(tracker.conversations, 
                                key=lambda x: x.quality_metrics.average_quality_score, reverse=True)
        else:
            sorted_convs = sorted(tracker.conversations, key=lambda x: x.timestamp, reverse=True)
        
        # Display detailed conversation info
        for i, conv in enumerate(sorted_convs):
            if conv.quality_metrics.overall_quality.value not in filter_quality:
                continue
            
            with st.expander(f"**{i+1}. {conv.topic}** - {conv.timestamp.strftime('%Y-%m-%d %H:%M')}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write("**Performance**")
                    st.write(f"Duration: {conv.duration_seconds:.2f}s")
                    st.write(f"Messages: {conv.messages_count}")
                    st.write(f"Latency: {conv.performance_metrics.latency_ms:.0f}ms")
                
                with col2:
                    st.write("**Tokens & Cost**")
                    st.write(f"Input: {conv.token_metrics.prompt_tokens}")
                    st.write(f"Output: {conv.token_metrics.completion_tokens}")
                    st.write(f"Cost: ${conv.token_metrics.estimated_cost:.4f}")
                
                with col3:
                    st.write("**Quality**")
                    st.write(f"Overall: {conv.quality_metrics.overall_quality.value}")
                    st.write(f"Score: {conv.quality_metrics.average_quality_score:.2f}")
                    st.write(f"Bias Risk: {conv.bias_assessment.bias_risk_level}")
    
    else:
        st.info("No conversations to display")

elif view_type == "📥 Import Logs":
    st.header("Import Observability Logs")
    
    st.markdown("""
    Load previously saved observability logs to view historical data.
    """)
    
    # Show available logs
    log_dir = Path("observability_logs")
    
    if log_dir.exists():
        log_files = list(log_dir.glob("*.json"))
        
        if log_files:
            st.subheader("Available Logs")
            
            selected_file = st.selectbox(
                "Select log file",
                [f.name for f in log_files]
            )
            
            if selected_file:
                file_path = log_dir / selected_file
                
                with open(file_path, 'r') as f:
                    log_data = json.load(f)
                
                st.subheader(f"📄 {selected_file}")
                st.json(log_data)
                
                # Download button
                with open(file_path, 'r') as f:
                    st.download_button(
                        label="📥 Download Log",
                        data=f.read(),
                        file_name=selected_file,
                        mime="application/json"
                    )
        else:
            st.info("No log files found in observability_logs directory")
    else:
        st.info("Observability logs directory not found. Generate content first!")

st.divider()
st.markdown("---")
st.markdown("""
**Responsible AI Observability System**
- Tracks token usage and costs
- Monitors content quality metrics  
- Detects potential bias
- Records performance metrics
- Enables compliance reporting
""")
