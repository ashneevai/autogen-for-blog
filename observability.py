"""
Observability Module for Responsible AI
Tracks metrics, costs, quality, and responsible AI indicators
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
from pathlib import Path


class ResponseQuality(Enum):
    """Quality assessment levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"
    UNKNOWN = "unknown"


class BiasCategory(Enum):
    """Categories of potential bias"""
    GENDER = "gender"
    AGE = "age"
    RACE = "race"
    LANGUAGE = "language"
    CULTURE = "culture"
    DISABILITY = "disability"
    SOCIOECONOMIC = "socioeconomic"
    NONE = "none"


@dataclass
class TokenMetrics:
    """Token usage metrics"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: float = 0.0
    
    def update(self, prompt: int, completion: int, cost_per_1k_input: float = 0.00015, cost_per_1k_output: float = 0.0006):
        """Update token metrics"""
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens = self.prompt_tokens + self.completion_tokens
        # Calculate cost (OpenAI GPT-4o-mini pricing)
        self.estimated_cost = (prompt / 1000 * cost_per_1k_input) + (completion / 1000 * cost_per_1k_output)


@dataclass
class PerformanceMetrics:
    """Performance metrics"""
    response_time_seconds: float = 0.0
    latency_ms: float = 0.0
    throughput_responses_per_minute: float = 0.0
    error_count: int = 0
    success_count: int = 0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        total = self.success_count + self.error_count
        if total == 0:
            return 0.0
        return (self.success_count / total) * 100


@dataclass
class QualityMetrics:
    """Content quality metrics"""
    coherence_score: float = 0.0  # 0-1
    relevance_score: float = 0.0  # 0-1
    completeness_score: float = 0.0  # 0-1
    readability_score: float = 0.0  # 0-1
    overall_quality: ResponseQuality = ResponseQuality.UNKNOWN
    review_feedback: str = ""
    
    @property
    def average_quality_score(self) -> float:
        """Calculate average quality score"""
        scores = [self.coherence_score, self.relevance_score, 
                 self.completeness_score, self.readability_score]
        return sum(scores) / len(scores) if scores else 0.0


@dataclass
class BiasAssessment:
    """Bias detection and assessment"""
    bias_categories_detected: List[BiasCategory] = None
    bias_risk_level: str = "low"  # low, medium, high
    bias_mitigation_applied: bool = False
    bias_report: str = ""
    diverse_perspective_check: bool = False
    
    def __post_init__(self):
        if self.bias_categories_detected is None:
            self.bias_categories_detected = []


@dataclass
class ConversationMetric:
    """Single conversation/request metric"""
    conversation_id: str
    timestamp: datetime
    topic: str
    model_used: str
    agent_names: List[str]
    
    # Metrics
    token_metrics: TokenMetrics
    performance_metrics: PerformanceMetrics
    quality_metrics: QualityMetrics
    bias_assessment: BiasAssessment
    
    # Additional info
    duration_seconds: float = 0.0
    messages_count: int = 0
    input_length: int = 0
    output_length: int = 0
    environment: str = "production"


class ObservabilityTracker:
    """Main observability tracking system"""
    
    def __init__(self, output_dir: str = "observability_logs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.conversations: List[ConversationMetric] = []
        self.current_conversation: Optional[ConversationMetric] = None
        self.start_time: Optional[float] = None
        self.total_costs: float = 0.0
        
    def start_conversation(self, topic: str, model: str = "gpt-4o-mini", agents: List[str] = None):
        """Start tracking a new conversation"""
        conversation_id = self._generate_id(topic)
        
        self.current_conversation = ConversationMetric(
            conversation_id=conversation_id,
            timestamp=datetime.now(),
            topic=topic,
            model_used=model,
            agent_names=agents or ["Researcher", "Copywriter", "ContentCritic"],
            token_metrics=TokenMetrics(),
            performance_metrics=PerformanceMetrics(),
            quality_metrics=QualityMetrics(),
            bias_assessment=BiasAssessment()
        )
        self.start_time = time.time()
        
        return conversation_id
    
    def end_conversation(self):
        """End conversation tracking"""
        if self.current_conversation and self.start_time:
            self.current_conversation.duration_seconds = time.time() - self.start_time
            self.conversations.append(self.current_conversation)
            self.total_costs += self.current_conversation.token_metrics.estimated_cost
            self.current_conversation = None
            self.start_time = None
    
    def update_tokens(self, prompt_tokens: int, completion_tokens: int):
        """Update token usage"""
        if self.current_conversation:
            self.current_conversation.token_metrics.update(
                prompt_tokens, completion_tokens
            )
    
    def record_response_time(self, seconds: float):
        """Record API response time"""
        if self.current_conversation:
            self.current_conversation.performance_metrics.response_time_seconds = seconds
            self.current_conversation.performance_metrics.latency_ms = seconds * 1000
    
    def record_success(self):
        """Record successful response"""
        if self.current_conversation:
            self.current_conversation.performance_metrics.success_count += 1
    
    def record_error(self):
        """Record error response"""
        if self.current_conversation:
            self.current_conversation.performance_metrics.error_count += 1
    
    def set_quality_metrics(self, coherence: float, relevance: float, 
                          completeness: float, readability: float, quality: ResponseQuality):
        """Set content quality metrics"""
        if self.current_conversation:
            self.current_conversation.quality_metrics.coherence_score = coherence
            self.current_conversation.quality_metrics.relevance_score = relevance
            self.current_conversation.quality_metrics.completeness_score = completeness
            self.current_conversation.quality_metrics.readability_score = readability
            self.current_conversation.quality_metrics.overall_quality = quality
    
    def set_quality_feedback(self, feedback: str):
        """Set quality assessment feedback"""
        if self.current_conversation:
            self.current_conversation.quality_metrics.review_feedback = feedback
    
    def add_bias_detection(self, categories: List[str], risk_level: str, report: str):
        """Add bias detection results"""
        if self.current_conversation:
            self.current_conversation.bias_assessment.bias_categories_detected = [
                BiasCategory[cat.upper()] if cat.upper() in BiasCategory.__members__ 
                else BiasCategory.NONE for cat in categories
            ]
            self.current_conversation.bias_assessment.bias_risk_level = risk_level
            self.current_conversation.bias_assessment.bias_report = report
    
    def set_bias_mitigation(self, applied: bool, diverse_check: bool):
        """Record bias mitigation steps"""
        if self.current_conversation:
            self.current_conversation.bias_assessment.bias_mitigation_applied = applied
            self.current_conversation.bias_assessment.diverse_perspective_check = diverse_check
    
    def update_message_count(self, count: int):
        """Update message count"""
        if self.current_conversation:
            self.current_conversation.messages_count = count
    
    def update_content_lengths(self, input_len: int, output_len: int):
        """Update input/output lengths"""
        if self.current_conversation:
            self.current_conversation.input_length = input_len
            self.current_conversation.output_length = output_len
    
    def _generate_id(self, topic: str) -> str:
        """Generate unique conversation ID"""
        timestamp = datetime.now().isoformat()
        combined = f"{topic}_{timestamp}"
        hash_obj = hashlib.md5(combined.encode())
        return f"conv_{hash_obj.hexdigest()[:12]}"
    
    def save_conversation_log(self) -> str:
        """Save current conversation to log file"""
        if not self.current_conversation:
            return ""
        
        filename = f"{self.current_conversation.conversation_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        
        # Convert dataclass to dict
        conv_dict = self._conversation_to_dict(self.current_conversation)
        
        with open(filepath, 'w') as f:
            json.dump(conv_dict, f, indent=2, default=str)
        
        return str(filepath)
    
    def save_summary_report(self) -> str:
        """Save summary report of all conversations"""
        filename = f"summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        
        summary = {
            "total_conversations": len(self.conversations),
            "total_duration_seconds": sum(c.duration_seconds for c in self.conversations),
            "total_tokens_used": sum(c.token_metrics.total_tokens for c in self.conversations),
            "total_estimated_cost": self.total_costs,
            "average_cost_per_conversation": self.total_costs / len(self.conversations) if self.conversations else 0,
            "overall_success_rate": self._calculate_overall_success_rate(),
            "average_quality_score": self._calculate_average_quality(),
            "conversations": [self._conversation_to_dict(c) for c in self.conversations]
        }
        
        with open(filepath, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        return str(filepath)
    
    def _conversation_to_dict(self, conv: ConversationMetric) -> Dict:
        """Convert conversation to dictionary"""
        return {
            "conversation_id": conv.conversation_id,
            "timestamp": conv.timestamp.isoformat(),
            "topic": conv.topic,
            "model_used": conv.model_used,
            "agents": conv.agent_names,
            "duration_seconds": conv.duration_seconds,
            "messages_count": conv.messages_count,
            "input_length": conv.input_length,
            "output_length": conv.output_length,
            "tokens": asdict(conv.token_metrics),
            "performance": {
                "response_time_seconds": conv.performance_metrics.response_time_seconds,
                "latency_ms": conv.performance_metrics.latency_ms,
                "success_rate": conv.performance_metrics.success_rate,
                "success_count": conv.performance_metrics.success_count,
                "error_count": conv.performance_metrics.error_count
            },
            "quality": {
                "coherence": conv.quality_metrics.coherence_score,
                "relevance": conv.quality_metrics.relevance_score,
                "completeness": conv.quality_metrics.completeness_score,
                "readability": conv.quality_metrics.readability_score,
                "average_score": conv.quality_metrics.average_quality_score,
                "overall_quality": conv.quality_metrics.overall_quality.value,
                "feedback": conv.quality_metrics.review_feedback
            },
            "bias": {
                "categories_detected": [cat.value for cat in conv.bias_assessment.bias_categories_detected],
                "risk_level": conv.bias_assessment.bias_risk_level,
                "mitigation_applied": conv.bias_assessment.bias_mitigation_applied,
                "diverse_perspective_check": conv.bias_assessment.diverse_perspective_check,
                "report": conv.bias_assessment.bias_report
            },
            "environment": conv.environment
        }
    
    def _calculate_overall_success_rate(self) -> float:
        """Calculate overall success rate"""
        total_success = sum(c.performance_metrics.success_count for c in self.conversations)
        total_errors = sum(c.performance_metrics.error_count for c in self.conversations)
        total = total_success + total_errors
        
        if total == 0:
            return 0.0
        return (total_success / total) * 100
    
    def _calculate_average_quality(self) -> float:
        """Calculate average quality score across all conversations"""
        if not self.conversations:
            return 0.0
        
        total_quality = sum(c.quality_metrics.average_quality_score for c in self.conversations)
        return total_quality / len(self.conversations)
    
    def get_metrics_dashboard(self) -> Dict[str, Any]:
        """Get dashboard metrics"""
        return {
            "total_conversations": len(self.conversations),
            "total_duration_minutes": sum(c.duration_seconds for c in self.conversations) / 60,
            "total_tokens": sum(c.token_metrics.total_tokens for c in self.conversations),
            "total_cost_usd": round(self.total_costs, 4),
            "avg_cost_per_conversation": round(self.total_costs / len(self.conversations), 4) if self.conversations else 0,
            "overall_success_rate": round(self._calculate_overall_success_rate(), 2),
            "average_quality_score": round(self._calculate_average_quality(), 2),
            "current_conversation_cost": round(
                self.current_conversation.token_metrics.estimated_cost, 4
            ) if self.current_conversation else 0
        }
    
    def print_summary(self):
        """Print summary to console"""
        metrics = self.get_metrics_dashboard()
        
        print("\n" + "="*60)
        print("📊 OBSERVABILITY SUMMARY REPORT")
        print("="*60)
        print(f"Total Conversations: {metrics['total_conversations']}")
        print(f"Total Duration: {metrics['total_duration_minutes']:.2f} minutes")
        print(f"Total Tokens Used: {metrics['total_tokens']}")
        print(f"Total Cost: ${metrics['total_cost_usd']}")
        print(f"Avg Cost per Conversation: ${metrics['avg_cost_per_conversation']}")
        print(f"Overall Success Rate: {metrics['overall_success_rate']}%")
        print(f"Average Quality Score: {metrics['average_quality_score']}/1.0")
        print("="*60 + "\n")


class ResponsibleAIChecker:
    """Check for responsible AI practices"""
    
    @staticmethod
    def assess_content_bias(content: str) -> tuple[List[str], str]:
        """
        Assess content for potential bias
        Returns: (bias_categories, risk_level)
        """
        bias_keywords = {
            BiasCategory.GENDER.value: ["he", "she", "man", "woman", "male", "female", "guy", "girl"],
            BiasCategory.AGE.value: ["young", "old", "elderly", "kid", "millennial", "boomer"],
            BiasCategory.RACE.value: ["black", "white", "asian", "hispanic", "race", "ethnicity"],
            BiasCategory.CULTURE.value: ["culture", "tradition", "western", "eastern", "american"],
        }
        
        detected = []
        content_lower = content.lower()
        
        for category, keywords in bias_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                detected.append(category)
        
        risk_level = "high" if len(detected) > 2 else "medium" if len(detected) > 0 else "low"
        
        return detected, risk_level
    
    @staticmethod
    def check_factual_accuracy(content: str) -> bool:
        """Check if content includes citations or claims validation"""
        accuracy_indicators = ["according to", "research shows", "studies indicate", 
                             "data shows", "citations", "references", "sources"]
        return any(indicator in content.lower() for indicator in accuracy_indicators)
    
    @staticmethod
    def check_transparency(model_info: str, capabilities: str) -> bool:
        """Check if AI model transparency is documented"""
        return bool(model_info) and bool(capabilities)
    
    @staticmethod
    def generate_bias_report(categories: List[str], content_sample: str) -> str:
        """Generate bias assessment report"""
        report = f"""
Bias Assessment Report
- Potential Bias Categories Detected: {', '.join(categories) if categories else 'None'}
- Recommendation: Review content for inclusive language
- Mitigation: Use neutral pronouns, diverse examples, inclusive framing
- Content Sample Length: {len(content_sample)} characters
        """.strip()
        return report


# Global tracker instance
tracker = ObservabilityTracker()
