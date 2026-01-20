"""
YouTube Channel Research & Blog Content Generator using AutoGen
This application uses AutoGen AI agents to research YouTube channels and create blog content
"""

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import TextMentionTermination, MaxMessageTermination
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
import os
from dotenv import load_dotenv
import asyncio

# Load environment variables
load_dotenv()


async def create_agents():
    """Create and configure the AutoGen agents"""
    
    # Get API key from environment
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables. Please set it in .env file")
    
    # Create the model client
    model_client = OpenAIChatCompletionClient(
        model="gpt-4o-mini",  # Using gpt-4o-mini for cost efficiency, change to "gpt-4" if needed
        api_key=api_key,
        temperature=0.7,
    )
    
    # Researcher Agent - researches YouTube channels
    researcher = AssistantAgent(
        name="Researcher",
        model_client=model_client,
        system_message="""You are an expert YouTube channel researcher. Your role is to:
        1. Analyze the given YouTube channel information
        2. Research the channel's niche, target audience, and content style
        3. Identify key themes, popular video topics, and content patterns
        4. Gather insights about the channel's subscriber engagement
        5. Provide a comprehensive research report with:
           - Channel overview (niche, target audience)
           - Top performing content themes
           - Content gaps and opportunities
           - Audience demographics and interests
           - Recommended blog topics based on the channel
        
        Present your findings in a structured format that the copywriter can use.
        After completing your research, hand over to the Copywriter.""",
    )
    
    # Copywriter Agent - creates blog content
    copywriter = AssistantAgent(
        name="Copywriter",
        model_client=model_client,
        system_message="""You are an expert blog content writer and copywriter. Your role is to:
        1. Review the research provided by the Researcher
        2. Create engaging, SEO-optimized blog content based on the research
        3. Write in a compelling style that matches the YouTube channel's tone
        4. Include:
           - Catchy headline
           - Engaging introduction
           - Well-structured main content with subheadings
           - Key takeaways or actionable insights
           - Strong conclusion with call-to-action
           - Meta description for SEO
        
        Your blog should be 800-1500 words, informative, and optimized for search engines.
        After completing the blog, hand over to the ContentCritic for review.""",
    )
    
    # Content Critic Agent - reviews and provides feedback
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
        
        If the content needs improvement, provide specific feedback to the Copywriter.
        If the content is excellent, approve it by saying "APPROVED" and then say TERMINATE.""",
    )
    
    return researcher, copywriter, critic


async def research_and_create_blog(youtube_channel_info: str):
    """
    Main function to orchestrate the research and blog creation process
    
    Args:
        youtube_channel_info: Information about the YouTube channel to research
    """
    
    # Create agents
    researcher, copywriter, critic = await create_agents()
    
    # Create termination conditions
    termination = TextMentionTermination("TERMINATE") | MaxMessageTermination(max_messages=15)
    
    # Create a round-robin group chat with all agents
    team = RoundRobinGroupChat(
        participants=[researcher, copywriter, critic],
        termination_condition=termination,
    )
    
    # Start the conversation
    initial_message = f"""We need to create a blog post about a YouTube channel. Here's the channel information:

{youtube_channel_info}

Researcher: Please analyze this YouTube channel and provide comprehensive research.
Copywriter: Based on the research, create an engaging blog post.
ContentCritic: Review the blog and provide feedback.

Let's begin!"""
    
    # Run the team chat and stream output
    print("\n🤖 Agents are working...\n")
    await Console(team.run_stream(task=initial_message))


async def main():
    """Main entry point"""
    print("=" * 70)
    print("YouTube Channel Research & Blog Content Generator")
    print("Powered by AutoGen AI")
    print("=" * 70)
    print()
    
    # Example YouTube channel information
    # In a real application, you could fetch this from YouTube API
    youtube_channel_info = """
Channel Name: Tech Insights Daily
Channel URL: youtube.com/@techinsightsdaily
Subscribers: 250K
Niche: Technology Reviews and Tutorials
Popular Videos:
- "10 AI Tools That Will Change Your Life in 2024" (500K views)
- "Python Automation for Beginners" (350K views)
- "ChatGPT vs Claude: Which is Better?" (450K views)
Target Audience: Tech enthusiasts, developers, and productivity seekers aged 25-40
Content Style: Educational, practical, with clear demonstrations
Upload Frequency: 3 videos per week
    """
    
    print("📺 Channel Information:")
    print(youtube_channel_info)
    print("\n" + "=" * 70)
    print("🚀 Starting AI agents...")
    print("=" * 70 + "\n")
    
    # Run the research and blog creation process
    await research_and_create_blog(youtube_channel_info)
    
    print("\n" + "=" * 70)
    print("✅ Process completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
