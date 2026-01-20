# YouTube Channel Research & Blog Content Generator

An intelligent application powered by AutoGen AI that uses multiple AI agents to research YouTube channels and automatically generate high-quality blog content.

## Features

- **Multi-Agent Architecture**: Uses specialized AI agents for different tasks
  - **Researcher Agent**: Analyzes YouTube channels and gathers insights
  - **Copywriter Agent**: Creates engaging, SEO-optimized blog content
  - **Content Critic Agent**: Reviews and provides quality feedback
  - **User Proxy Agent**: Manages the workflow and human interaction

- **Automated Workflow**: Agents collaborate autonomously to complete the task
- **SEO-Optimized Content**: Generates blog posts with proper structure and keywords
- **Customizable**: Easy to modify agent behavior and content style

## Prerequisites

- Python 3.8 or higher
- OpenAI API key
- (Optional) YouTube Data API key for fetching real channel data

## Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd "c:\Users\LENOVO\Documents\Google ADK\Autogen"
   ```

2. **Create and activate virtual environment** (already done)
   ```bash
   # The venv is already set up
   ```

3. **Install required packages**
   ```bash
   "C:/Users/LENOVO/Documents/Google ADK/Autogen/venv/Scripts/python.exe" -m pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key:
   ```bash
   copy .env.example .env
   ```
   - Edit `.env` and add your API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

## Usage

### Web UI (Recommended)

Launch the interactive web interface for easy blog generation:

```bash
"C:/Users/LENOVO/Documents/Google ADK/Autogen/venv/Scripts/python.exe" -m streamlit run app.py
```

This will open a web browser with:
- Simple topic input form
- Real-time AI agent collaboration
- Observability metrics and tracking
- Responsible AI assessment
- Download capabilities

### Observability Dashboard

View comprehensive observability metrics across all conversations:

```bash
"C:/Users/LENOVO/Documents/Google ADK/Autogen/venv/Scripts/python.exe" -m streamlit run dashboard.py
```

**Dashboard Features:**
- 📈 Overview metrics and summaries
- 💰 Cost analysis and projections
- ✅ Responsible AI assessment and bias detection
- 📋 Detailed conversation analytics
- 📥 Import and view historical logs

### Command Line Usage

Run the application with the default example:

```bash
"C:/Users/LENOVO/Documents/Google ADK/Autogen/venv/Scripts/python.exe" youtube_blog_generator.py
```

### Customizing Channel Information

Edit the `youtube_channel_info` variable in `youtube_blog_generator.py` to research different channels:

```python
youtube_channel_info = """
Channel Name: Your Channel Name
Channel URL: youtube.com/@yourchannelname
Subscribers: 100K
Niche: Your niche
Popular Videos:
- "Video Title 1" (views)
- "Video Title 2" (views)
Target Audience: Your target audience description
Content Style: Your content style description
Upload Frequency: X videos per week
"""
```

## How It Works

1. **User provides YouTube channel information** - Channel details are input into the system
2. **Researcher Agent analyzes** - Conducts comprehensive research on the channel
3. **Copywriter Agent creates content** - Writes an engaging blog post based on research
4. **Content Critic reviews** - Provides feedback and ensures quality
5. **Final output** - Polished blog content ready for publication

## Project Structure

```
Autogen/
├── app.py                          # Main Streamlit web UI
├── dashboard.py                    # Observability dashboard
├── youtube_blog_generator.py       # CLI application
├── observability.py               # Responsible AI module
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment variables
├── .env                          # Your API keys (create this)
├── .gitignore                    # Git ignore configuration
├── README.md                     # This file
├── venv/                         # Virtual environment
├── observability_logs/           # Generated observability logs
└── workspace/                    # AutoGen workspace (created at runtime)
```

## Configuration

### Agent Configuration

You can customize agent behavior by modifying their `system_message` in the `create_agents()` function:

- **Temperature**: Adjust creativity (0.0 - 1.0) in `llm_config`
- **Max Rounds**: Change `max_round` in `GroupChat` configuration
- **Models**: Switch between GPT-3.5-turbo, GPT-4, etc. in `config_list`

### LLM Configuration

```python
llm_config = {
    "config_list": config_list,
    "temperature": 0.7,  # Adjust for creativity
    "timeout": 120,      # Request timeout
}
```

## Advanced Features

### Adding YouTube API Integration

To fetch real YouTube data, uncomment and implement the YouTube API functions:

1. Enable YouTube Data API v3 in Google Cloud Console
2. Add your YouTube API key to `.env`
3. Use the `google-api-python-client` library to fetch channel data

Example:
```python
from googleapiclient.discovery import build

def fetch_youtube_data(channel_id):
    youtube = build('youtube', 'v3', developerKey=os.getenv('YOUTUBE_API_KEY'))
    # Fetch channel statistics, videos, etc.
    pass
```

## Troubleshooting

### Common Issues

1. **API Key Error**
   - Ensure your `.env` file exists and contains a valid OpenAI API key
   - Check that the key starts with `sk-`

2. **Import Errors**
   - Make sure all dependencies are installed: `pip install -r requirements.txt`
   - Verify you're using the correct Python environment

3. **Agent Not Responding**
   - Check your internet connection
   - Verify API key has sufficient credits
   - Try increasing the timeout in `llm_config`

## Cost Considerations

- This application uses OpenAI's API, which incurs costs based on token usage
- GPT-4 is more expensive but produces better results than GPT-3.5-turbo
- Adjust `max_round` to limit the number of agent interactions

## Examples

### Example Output

The application will generate:
- Comprehensive research report about the YouTube channel
- A complete blog post (800-1500 words) with:
  - Catchy headline
  - Introduction
  - Well-structured content with subheadings
  - Key takeaways
  - Conclusion with CTA
  - Meta description

## Future Enhancements

- [ ] Direct YouTube API integration for real-time data
- [ ] Support for multiple blog formats (listicles, how-tos, reviews)
- [ ] Export to different formats (Markdown, HTML, WordPress)
- [ ] Bulk processing for multiple channels
- [ ] Custom prompt templates
- [ ] Integration with content management systems

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review AutoGen documentation: https://microsoft.github.io/autogen/
3. Check OpenAI API status: https://status.openai.com/

## Credits

Built with:
- [AutoGen](https://github.com/microsoft/autogen) - Multi-agent framework by Microsoft
- [OpenAI API](https://openai.com/) - Large language models

---

**Happy Content Creation! 🚀**
