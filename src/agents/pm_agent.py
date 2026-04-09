"""Product Manager Agent for war room system."""
from typing import Dict, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import setup_logger

logger = setup_logger("pm_agent")


class PMAgent:
    """Product Manager Agent - Focuses on user impact and success criteria."""
    
    def __init__(self):
        """Initialize PM Agent."""
        self.role = "Product Manager"
        self.focus_areas = ["user_experience", "feature_adoption", "success_metrics"]
        logger.info("PM Agent initialized")
    
    def analyze(
        self, 
        metrics: Dict[str, Any], 
        feedback: Dict[str, Any], 
        release_notes: Dict[str, Any], 
        tools: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze from product perspective.
        
        Args:
            metrics: Metrics data
            feedback: User feedback data
            release_notes: Release information
            tools: Analysis tools
            
        Returns:
            Product analysis results
        """
        logger.info("PM Agent starting analysis...")
        
        # Analyze metrics
        metrics_analysis = tools["metrics_analyzer"].analyze_metrics(metrics["metrics"])
        sentiment_analysis = tools["sentiment_analyzer"].analyze_sentiment(feedback["feedback"])
        
        # Assess against success criteria
        target_metrics = release_notes["release"]["target_metrics"]
        latest_metrics = metrics["metrics"][-1]
        
        success_assessment = {}
        for metric, target in target_metrics.items():
            if "threshold" in metric:
                metric_name = metric.replace("_threshold", "")
                actual = latest_metrics.get(metric_name, 0)
                success_assessment[metric_name] = {
                    "target": target,
                    "actual": actual,
                    "met": actual <= target if "latency" in metric or "crash" in metric else actual >= target,
                    "gap": actual - target
                }
            else:
                actual = latest_metrics.get(metric, 0)
                success_assessment[metric] = {
                    "target": target,
                    "actual": actual,
                    "met": actual >= target,
                    "gap": actual - target
                }
        
        # Feature adoption analysis
        adoption_rate = latest_metrics.get("feature_adoption_rate", 0)
        adoption_status = "excellent" if adoption_rate > 30 else "good" if adoption_rate > 20 else "concerning"
        
        # User satisfaction assessment
        avg_rating = sentiment_analysis.get("average_rating", 0)
        negative_pct = sentiment_analysis["sentiment_breakdown"]["negative_pct"]
        
        user_satisfaction = "high" if avg_rating >= 4 and negative_pct < 20 else \
                           "medium" if avg_rating >= 3 and negative_pct < 40 else "low"
        
        analysis = {
            "agent": self.role,
            "timestamp": metrics["metrics"][-1]["date"],
            "feature_adoption": {
                "current_rate": adoption_rate,
                "target_rate": target_metrics["feature_adoption_rate"],
                "status": adoption_status,
                "trend": "growing" if adoption_rate > metrics["metrics"][0]["feature_adoption_rate"] else "declining"
            },
            "success_criteria_assessment": success_assessment,
            "user_satisfaction": {
                "level": user_satisfaction,
                "average_rating": avg_rating,
                "negative_feedback_pct": negative_pct,
                "key_concerns": [theme["theme"] for theme in sentiment_analysis["key_themes"][:3]]
            },
            "key_insights": self._generate_insights(
                metrics_analysis, 
                sentiment_analysis, 
                success_assessment,
                adoption_rate
            ),
            "recommendation": self._generate_recommendation(
                success_assessment,
                negative_pct,
                adoption_rate,
                target_metrics
            )
        }
        
        logger.info(f"PM Agent analysis complete. Recommendation: {analysis['recommendation']['decision']}")
        return analysis
    
    def _generate_insights(self, metrics_analysis, sentiment_analysis, success_assessment, adoption_rate):
        """Generate key insights."""
        insights = []
        
        # Feature adoption insight
        insights.append(f"Feature adoption at {adoption_rate:.1f}%, showing strong user interest")
        
        # Success criteria insight
        met_count = sum(1 for v in success_assessment.values() if v.get("met", False))
        total_count = len(success_assessment)
        insights.append(f"Meeting {met_count}/{total_count} success criteria")
        
        # User feedback insight
        negative_pct = sentiment_analysis["sentiment_breakdown"]["negative_pct"]
        if negative_pct > 40:
            insights.append(f"High negative feedback ({negative_pct:.1f}%) indicates serious user concerns")
        
        # Critical issues
        if metrics_analysis["alerts"]:
            insights.append(f"{len(metrics_analysis['alerts'])} critical alerts detected")
        
        return insights
    
    def _generate_recommendation(self, success_assessment, negative_pct, adoption_rate, targets):
        """Generate product recommendation."""
        # Count critical failures
        critical_failures = []
        
        for metric, assessment in success_assessment.items():
            if not assessment.get("met", True):
                if "crash" in metric or "retention" in metric:
                    critical_failures.append(metric)
        
        # Decision logic
        if len(critical_failures) >= 2 or negative_pct > 50:
            decision = "ROLL_BACK"
            rationale = "Multiple critical metrics failing and high negative feedback"
        elif len(critical_failures) == 1 or negative_pct > 35:
            decision = "PAUSE"
            rationale = "Some critical concerns need addressing before full rollout"
        elif adoption_rate > targets["feature_adoption_rate"] and negative_pct < 30:
            decision = "PROCEED"
            rationale = "Strong adoption and acceptable user satisfaction"
        else:
            decision = "PAUSE"
            rationale = "Mixed signals - need more data or improvements"
        
        return {
            "decision": decision,
            "rationale": rationale,
            "confidence": "high" if len(critical_failures) > 1 or negative_pct > 40 else "medium",
            "critical_issues": critical_failures
        }
