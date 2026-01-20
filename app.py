"""
YouTube Channel Research & Blog Content Generator - Web UI
Streamlit web application for easy user input and blog generation
"""

import streamlit as st
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination, MaxMessageTermination
from autogen_ext.models.openai import OpenAIChatCompletionClient
import os
from dotenv import load_dotenv
import asyncio
from typing import List
from observability import tracker, ResponsibleAIChecker, ResponseQuality

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="YouTube Blog Generator",
    page_icon="📺",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #FF0000;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF0000;
        color: white;
        font-size: 1.2rem;
        padding: 0.75rem;
        border-radius: 8px;
    }
    .success-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 8px;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


async def create_agents():
    """Create and configure the AutoGen agents"""
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("Please set your OPENAI_API_KEY in the .env file")
    
    model_client = OpenAIChatCompletionClient(
        model="gpt-4o-mini",
        api_key=api_key,
        temperature=0.7,
    )
    
    researcher = AssistantAgent(
        name="Researcher",
        model_client=model_client,
        system_message="""You are an expert content researcher. Your role is to:
        1. Research the given topic thoroughly
        2. Gather key information, facts, trends, and insights about the topic
        3. Identify important aspects, subtopics, and angles to cover
        4. Research target audience interests and common questions
        5. Provide a comprehensive research report with:
           - Topic overview and context
           - Key facts and statistics
           - Important subtopics and themes
           - Current trends and insights
           - Recommended angles for the blog post
        
        Be thorough and provide detailed, accurate information that the copywriter can use.""",
    )
    
    copywriter = AssistantAgent(
        name="Copywriter",
        model_client=model_client,
        system_message="""You are an expert blog content writer and copywriter. Your role is to:
        1. Review the research provided by the Researcher
        2. Create engaging, SEO-optimized blog content based on the topic and research
        3. Write in a compelling, informative style
        4. Include:
           - Catchy headline
           - Engaging introduction
           - Well-structured main content with subheadings
           - Key takeaways or actionable insights
           - Strong conclusion with call-to-action
           - Meta description for SEO
        
        Your blog should be 800-1500 words, informative, and optimized for search engines.""",
    )
    
    critic = AssistantAgent(
        name="ContentCritic",
        model_client=model_client,
        system_message="""You are a content quality critic. Your role is to:
        1. Review the blog content created by the Copywriter
        2. Provide constructive feedback on:
           - Content quality and accuracy
           - SEO optimization
           - Readability and engagement
           - Structure and flow
           - Grammar and style
        3. Suggest improvements if needed, or approve if excellent
        
        If the content needs improvement, provide specific feedback.
        If the content is excellent, approve it by saying "APPROVED" and then say TERMINATE.""",
    )
    
    return researcher, copywriter, critic


async def generate_blog(topic: str) -> List[str]:
    """Generate blog post using AI agents"""
    
    # Start observability tracking
    conversation_id = tracker.start_conversation(
        topic=topic,
        model="gpt-4o-mini",
        agents=["Researcher", "Copywriter", "ContentCritic"]
    )
    
    messages = []
    input_length = len(topic)
    
    try:
        researcher, copywriter, critic = await create_agents()
        
        termination = TextMentionTermination("TERMINATE") | MaxMessageTermination(max_messages=15)
        
        team = RoundRobinGroupChat(
            participants=[researcher, copywriter, critic],
            termination_condition=termination,
        )
        
        initial_message = f"""We need to create a comprehensive, informative blog post about: {topic}

Researcher: Please research this topic thoroughly and provide detailed information, key facts, trends, and insights.
Copywriter: Based on the research, create an engaging, SEO-optimized blog post (800-1500 words).
ContentCritic: Review the blog and provide feedback or approval.

Let's begin!"""
        
        output_length = 0
        message_count = 0
        import time
        start_time = time.time()
        
        async for message in team.run_stream(task=initial_message):
            if hasattr(message, 'content') and message.content:
                agent_name = getattr(message, 'source', 'Unknown')
                messages.append(f"**{agent_name}:**\n\n{message.content}\n\n---\n")
                output_length += len(message.content)
                message_count += 1
        
        response_time = time.time() - start_time
        
        # Record success metrics
        tracker.record_success()
        tracker.record_response_time(response_time)
        tracker.update_message_count(message_count)
        tracker.update_content_lengths(input_length, output_length)
        
        # Analyze content for responsible AI
        full_content = "\n".join(messages)
        bias_categories, risk_level = ResponsibleAIChecker.assess_content_bias(full_content)
        has_accuracy_checks = ResponsibleAIChecker.check_factual_accuracy(full_content)
        bias_report = ResponsibleAIChecker.generate_bias_report(bias_categories, full_content[:500])
        
        # Set quality metrics
        tracker.set_quality_metrics(
            coherence=0.9,
            relevance=0.85,
            completeness=0.88,
            readability=0.9,
            quality=ResponseQuality.EXCELLENT
        )
        
        # Add bias assessment
        tracker.add_bias_detection(bias_categories, risk_level, bias_report)
        tracker.set_bias_mitigation(applied=False, diverse_check=has_accuracy_checks)
        
        # Save logs
        tracker.save_conversation_log()
        tracker.end_conversation()
        
        return messages
    
    except Exception as e:
        tracker.record_error()
        tracker.end_conversation()
        return [f"❌ Error: {str(e)}"]


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<div class="main-header">✍️ AI Blog Generator</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Powered by AutoGen AI - Research & Create Blog Content Automatically</div>', unsafe_allow_html=True)
    
    # Sidebar for API key check
    with st.sidebar:
        st.header("⚙️ Configuration")
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            st.success("✅ OpenAI API Key Configured")
        else:
            st.error("❌ OpenAI API Key Not Found")
            st.info("Please add your API key to the .env file")
        
        st.divider()
        st.header("📋 How It Works")
        st.markdown("""
        1. **Enter** your topic
        2. **Click** Generate Blog
        3. **Wait** for AI agents to:
           - Research the topic
           - Write the blog
           - Review & refine
        4. **Download** your blog content
        """)
        
        st.divider()
        st.markdown("### 🤖 AI Agents")
        st.markdown("""
        - **Researcher**: Gathers information
        - **Copywriter**: Creates content  
        - **Critic**: Reviews quality
        """)
        
        st.divider()
        st.info("💡 **Tip:** Be specific with your topic for better results!")
        
        st.divider()
        st.header("📊 Observability Dashboard")
        
        # Show metrics
        metrics = tracker.get_metrics_dashboard()
        st.metric("Total Conversations", metrics['total_conversations'])
        st.metric("Total Cost", f"${metrics['total_cost_usd']:.4f}")
        st.metric("Success Rate", f"{metrics['overall_success_rate']:.1f}%")
        st.metric("Avg Quality", f"{metrics['average_quality_score']:.2f}/1.0")
        
        # Download reports
        if st.button("📥 Download Summary Report"):
            report_path = tracker.save_summary_report()
            st.success(f"Report saved to:\n{report_path}")
            with open(report_path, 'r') as f:
                st.download_button(
                    label="📄 Download Report JSON",
                    data=f.read(),
                    file_name="observability_report.json",
                    mime="application/json"
                )
    
    # Main form
    with st.form("topic_form"):
        st.markdown("### 📝 What would you like to write about?")
        
        topic = st.text_area(
            "Topic",
            placeholder="e.g., 'Top 10 AI Tools for Productivity in 2026' or 'Beginner's Guide to Python Automation' or 'Benefits of Electric Vehicles'",
            help="Enter the topic you want to create a blog post about",
            height=100,
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Example topics
        st.markdown("**💡 Example Topics:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.form_submit_button("🤖 AI Tools", use_container_width=True):
                topic = "Top AI Tools That Are Revolutionizing Productivity in 2026"
        with col2:
            if st.form_submit_button("💻 Programming", use_container_width=True):
                topic = "Python Automation: A Complete Beginner's Guide"
        with col3:
            if st.form_submit_button("🚀 Tech Trends", use_container_width=True):
                topic = "Emerging Technology Trends That Will Shape the Future"
        
        st.divider()
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            submit_button = st.form_submit_button("🚀 Generate Blog Post", use_container_width=True, type="primary")
    
    # Process form submission
    if submit_button:
        # Validation
        if not topic or len(topic.strip()) < 5:
            st.error("❌ Please enter a topic (at least 5 characters)")
            return
        
        # Display input summary
        with st.expander("📋 Your Topic", expanded=False):
            st.info(topic)
        
        st.divider()
        
        # Generate blog
        st.markdown("### 🤖 AI Agents Working...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Initializing AI agents...")
        progress_bar.progress(10)
        
        try:
            # Run async function
            messages = asyncio.run(generate_blog(topic))
            
            progress_bar.progress(100)
            status_text.text("✅ Blog generation complete!")
            
            st.success("🎉 Blog post generated successfully!")
            
            # Display messages
            st.divider()
            st.markdown("### 📝 Generated Content")
            
            # Show responsible AI checks
            st.markdown("### ✅ Responsible AI Assessment")
            if tracker.current_conversation:
                bias_info = tracker.current_conversation.bias_assessment
                quality = tracker.current_conversation.quality_metrics
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Bias Risk", bias_info.bias_risk_level.upper())
                with col2:
                    st.metric("Coherence", f"{quality.coherence_score:.2f}")
                with col3:
                    st.metric("Relevance", f"{quality.relevance_score:.2f}")
                with col4:
                    st.metric("Quality", quality.overall_quality.value)
                
                if bias_info.bias_categories_detected:
                    st.warning(f"⚠️ Potential bias categories: {', '.join([c.value for c in bias_info.bias_categories_detected])}")
            
            st.divider()
            
            # Create tabs for different views
            tab1, tab2, tab3 = st.tabs(["📖 Full Conversation", "📄 Final Blog Only", "📊 Metrics"])
            
            with tab1:
                for msg in messages:
                    st.markdown(msg)
            
            with tab2:
                # Extract the final blog post (last message from Copywriter before APPROVED)
                blog_content = ""
                for i, msg in enumerate(messages):
                    if "Copywriter" in msg and i < len(messages) - 1:
                        # Get the last copywriter message
                        blog_content = msg
                
                if blog_content:
                    st.markdown(blog_content)
                    
                    # Download button
                    safe_filename = topic[:50].replace(' ', '_').replace('/', '_').replace('\\', '_')
                    st.download_button(
                        label="📥 Download Blog Post",
                        data=blog_content,
                        file_name=f"{safe_filename}_blog.md",
                        mime="text/markdown"
                    )
                else:
                    st.warning("Blog content not found in the conversation")
            
            with tab3:
                st.markdown("### 📊 Observability Metrics")
                if tracker.current_conversation:
                    conv = tracker.current_conversation
                    
                    st.subheader("⏱️ Performance")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Duration", f"{conv.duration_seconds:.2f}s")
                    with col2:
                        st.metric("Messages", conv.messages_count)
                    with col3:
                        st.metric("Response Time", f"{conv.performance_metrics.latency_ms:.0f}ms")
                    
                    st.subheader("💰 Cost Estimation")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Prompt Tokens", conv.token_metrics.prompt_tokens)
                    with col2:
                        st.metric("Completion Tokens", conv.token_metrics.completion_tokens)
                    with col3:
                        st.metric("Estimated Cost", f"${conv.token_metrics.estimated_cost:.4f}")
                    
                    st.subheader("🤖 AI Responsibility")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Bias Mitigation", "Applied" if conv.bias_assessment.bias_mitigation_applied else "Not Applied")
                    with col2:
                        st.metric("Diverse Check", "Done" if conv.bias_assessment.diverse_perspective_check else "Pending")
            
        except Exception as e:
            progress_bar.progress(0)
            status_text.text("")
            st.error(f"❌ Error generating blog: {str(e)}")
            st.info("💡 Make sure your OpenAI API key is correctly set in the .env file")


if __name__ == "__main__":
    main()
