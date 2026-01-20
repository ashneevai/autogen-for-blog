# Responsible AI Observability Module - Quick Start Guide

## Overview

The Observability Module tracks and monitors responsible AI practices across all conversations:
- **Token Usage & Costs**: Track API usage and expenses
- **Quality Metrics**: Coherence, relevance, completeness, readability
- **Bias Detection**: Identifies potential bias categories and risk levels
- **Performance Metrics**: Response time, latency, throughput
- **Compliance Logging**: JSON logs for auditing and compliance

## Core Components

### 1. ObservabilityTracker
Main tracking system that records all metrics for conversations.

```python
from observability import tracker

# Start tracking
conversation_id = tracker.start_conversation(
    topic="Your topic",
    model="gpt-4o-mini",
    agents=["Researcher", "Copywriter", "ContentCritic"]
)

# Record metrics
tracker.update_tokens(prompt_tokens=100, completion_tokens=50)
tracker.record_response_time(seconds=5.2)
tracker.record_success()

# Set quality scores
tracker.set_quality_metrics(
    coherence=0.9,
    relevance=0.85,
    completeness=0.88,
    readability=0.9,
    quality=ResponseQuality.EXCELLENT
)

# End conversation
tracker.end_conversation()

# Get dashboard metrics
metrics = tracker.get_metrics_dashboard()
print(metrics)

# Save reports
tracker.save_conversation_log()  # Individual log
tracker.save_summary_report()    # Summary of all conversations
```

### 2. ResponsibleAIChecker
Utility class for assessing responsible AI practices.

```python
from observability import ResponsibleAIChecker

# Check for bias
categories, risk_level = ResponsibleAIChecker.assess_content_bias(content)

# Check factual accuracy indicators
has_citations = ResponsibleAIChecker.check_factual_accuracy(content)

# Check transparency
is_transparent = ResponsibleAIChecker.check_transparency(model_info, capabilities)

# Generate report
report = ResponsibleAIChecker.generate_bias_report(categories, content_sample)
```

### 3. Data Classes

#### TokenMetrics
```python
TokenMetrics(
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    estimated_cost: float
)
```

#### PerformanceMetrics
```python
PerformanceMetrics(
    response_time_seconds: float,
    latency_ms: float,
    success_rate: float (calculated),
    success_count: int,
    error_count: int
)
```

#### QualityMetrics
```python
QualityMetrics(
    coherence_score: float (0-1),
    relevance_score: float (0-1),
    completeness_score: float (0-1),
    readability_score: float (0-1),
    overall_quality: ResponseQuality,
    review_feedback: str
)
```

#### BiasAssessment
```python
BiasAssessment(
    bias_categories_detected: List[BiasCategory],
    bias_risk_level: str,  # low, medium, high
    bias_mitigation_applied: bool,
    bias_report: str,
    diverse_perspective_check: bool
)
```

## Enumerations

### ResponseQuality
- EXCELLENT - High quality content
- GOOD - Good quality content
- ACCEPTABLE - Acceptable quality
- POOR - Low quality
- UNKNOWN - Quality not assessed

### BiasCategory
- GENDER
- AGE
- RACE
- LANGUAGE
- CULTURE
- DISABILITY
- SOCIOECONOMIC
- NONE

## Output and Logging

### Conversation Log
Individual JSON file per conversation:
```
observability_logs/conv_abc123def456_20260120_143022.json
```

Contains:
- Conversation metadata
- All metrics (tokens, performance, quality, bias)
- Timestamps and durations
- Agent interactions
- Environment information

### Summary Report
Overall statistics across all conversations:
```
observability_logs/summary_report_20260120_143022.json
```

Contains:
- Aggregate metrics
- Total costs and tokens
- Average quality scores
- Success rates
- All conversation details

## Dashboard Features

### Overview Tab
- Total conversations count
- Total and average duration
- Token usage statistics
- Success rates
- Quality scores

### Costs Tab
- Total API costs
- Cost per conversation
- Token breakdown
- Cost projections (10, 100, 30-day)

### Responsible AI Tab
- Bias detection summary
- Risk level distribution
- Quality metrics averages
- Detailed bias analysis
- Recommendations

### Conversations Tab
- Sortable conversation list
- Filterby quality level
- Detailed conversation information
- Individual metrics for each session

### Import Logs Tab
- Browse saved log files
- View historical data
- Download logs

## Metrics Dashboard

```python
metrics = tracker.get_metrics_dashboard()

# Returns:
{
    'total_conversations': int,
    'total_duration_minutes': float,
    'total_tokens': int,
    'total_cost_usd': float,
    'avg_cost_per_conversation': float,
    'overall_success_rate': float (0-100),
    'average_quality_score': float (0-1.0),
    'current_conversation_cost': float
}
```

## Responsible AI Best Practices

### 1. Quality Assurance
- Track coherence, relevance, completeness
- Monitor readability scores
- Review feedback from content critics
- Set minimum quality thresholds

### 2. Bias Mitigation
- Regularly assess content for bias
- Monitor bias risk levels
- Apply diverse perspective checks
- Document mitigation strategies

### 3. Transparency
- Document model capabilities
- Track accuracy indicators (citations)
- Log all decisions and reasoning
- Maintain audit trails

### 4. Cost Control
- Monitor token usage trends
- Track API costs per conversation
- Set budgets and alerts
- Optimize prompts for efficiency

### 5. Compliance
- Save comprehensive logs
- Generate summary reports
- Track success/error rates
- Monitor performance metrics

## Integration with Main App

The observability module is automatically integrated in `app.py`:

1. **Starts tracking** when conversation begins
2. **Records metrics** during generation
3. **Analyzes bias** after content creation
4. **Saves logs** automatically
5. **Displays dashboard** in sidebar and metrics tab

## Usage Examples

### Example 1: Generate Blog with Tracking
```python
# In app.py, tracking happens automatically
# See integrated code in generate_blog() function
```

### Example 2: Custom Integration
```python
from observability import tracker, ResponsibleAIChecker, ResponseQuality

# Start conversation
tracker.start_conversation("AI Ethics", model="gpt-4")

# Do your AI work
# ... generate content ...

# Record metrics
tracker.update_tokens(1000, 500)
tracker.record_response_time(3.5)
tracker.record_success()

# Assess quality
tracker.set_quality_metrics(0.95, 0.92, 0.90, 0.93, ResponseQuality.EXCELLENT)

# Check for bias
bias_cats, risk = ResponsibleAIChecker.assess_content_bias(content)
tracker.add_bias_detection(bias_cats, risk, "No significant bias detected")

# End and save
tracker.end_conversation()
tracker.save_conversation_log()
```

### Example 3: Generate Reports
```python
# Save individual conversation log
log_path = tracker.save_conversation_log()
print(f"Log saved to: {log_path}")

# Save summary of all conversations
summary_path = tracker.save_summary_report()
print(f"Summary saved to: {summary_path}")

# Print summary to console
tracker.print_summary()
```

## Compliance and Auditing

### For Internal Use
- Review metrics dashboards regularly
- Monitor cost trends
- Track quality improvements
- Assess bias mitigation effectiveness

### For External Reporting
- Export summary reports
- Include in compliance documentation
- Share responsible AI metrics
- Demonstrate transparency and fairness

### For Research
- Analyze patterns across conversations
- Identify optimization opportunities
- Benchmark quality metrics
- Track improvements over time

## Troubleshooting

### No Logs Being Saved
- Check that `observability_logs` directory exists
- Verify write permissions
- Ensure `tracker.end_conversation()` is called

### Missing Metrics
- Verify all tracking calls are made
- Check for exceptions that skip tracking
- Review generate_blog() implementation

### Cost Calculations Off
- Verify GPT model pricing in TokenMetrics.update()
- Check token counts from OpenAI API
- Review estimated vs actual costs

## Future Enhancements

- [ ] Real-time cost alerts
- [ ] Automated bias mitigation suggestions
- [ ] A/B testing frameworks
- [ ] Custom metric definitions
- [ ] Database integration for large-scale tracking
- [ ] Advanced analytics and ML-based insights
- [ ] Integration with external compliance tools

---

**For more information, see the main [README.md](README.md)**
