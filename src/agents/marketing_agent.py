"""Marketing Agent for war room system."""
from typing import Dict, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import setup_logger

logger = setup_logger("marketing_agent")


class MarketingAgent:
    """Marketing Agent - Assess messaging and customer perception."""
    
    def __init__(self):
        """Initialize Marketing Agent."""
        self.role = "Marketing Specialist"
        self.focus_areas = ["customer_perception", "messaging", "brand_impact"]
        logger.info("Marketing Agent initialized")
    
    def analyze(
        self,
        metrics: Dict[str, Any],
        feedback: Dict[str, Any],
        release_notes: Dict[str, Any],
        tools: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze from marketing perspective.
        
        Args:
            metrics: Metrics data
            feedback: User feedback data
            release_notes: Release information
            tools: Analysis tools
            
        Returns:
            Marketing analysis results
        """
        logger.info("Marketing Agent starting perception analysis...")
        
        # Sentiment analysis
        sentiment_analysis = tools["sentiment_analyzer"].analyze_sentiment(feedback["feedback"])
        
        # Customer perception assessment
        perception = self._assess_perception(sentiment_analysis)
        
        # Brand impact analysis
        brand_impact = self._analyze_brand_impact(sentiment_analysis, metrics["metrics"])
        
        # Communication strategy
        comm_strategy = self._develop_communication_strategy(
            perception,
            sentiment_analysis,
            release_notes
        )
        
        # Messaging recommendations
        messaging = self._generate_messaging_recommendations(
            sentiment_analysis,
            perception
        )
        
        analysis = {
            "agent": self.role,
            "timestamp": metrics["metrics"][-1]["date"],
            "customer_perception": perception,
            "brand_impact": brand_impact,
            "sentiment_breakdown": sentiment_analysis["sentiment_breakdown"],
            "key_themes": sentiment_analysis["key_themes"][:5],
            "communication_strategy": comm_strategy,
            "messaging_recommendations": messaging,
            "social_media_readiness": self._assess_social_readiness(sentiment_analysis),
            "recommendation": self._generate_marketing_recommendation(perception, brand_impact)
        }
        
        logger.info(f"Marketing Agent analysis complete. Brand impact: {brand_impact['impact_level']}")
        return analysis
    
    def _assess_perception(self, sentiment_analysis):
        """Assess overall customer perception."""
        positive_pct = sentiment_analysis["sentiment_breakdown"]["positive_pct"]
        negative_pct = sentiment_analysis["sentiment_breakdown"]["negative_pct"]
        avg_rating = sentiment_analysis["average_rating"]
        
        if positive_pct > 50 and avg_rating >= 4:
            overall = "highly_positive"
        elif positive_pct > 35 and avg_rating >= 3.5:
            overall = "positive"
        elif negative_pct > 50 or avg_rating < 2.5:
            overall = "negative"
        elif negative_pct > 35 or avg_rating < 3:
            overall = "concerning"
        else:
            overall = "mixed"
        
        return {
            "overall_perception": overall,
            "positive_sentiment_pct": positive_pct,
            "negative_sentiment_pct": negative_pct,
            "average_rating": avg_rating,
            "net_sentiment": positive_pct - negative_pct
        }
    
    def _analyze_brand_impact(self, sentiment_analysis, metrics_data):
        """Analyze impact on brand reputation."""
        negative_pct = sentiment_analysis["sentiment_breakdown"]["negative_pct"]
        concern_level = sentiment_analysis["concern_level"]
        
        # Check for viral negative themes
        negative_themes = [
            theme for theme in sentiment_analysis["key_themes"]
            if theme["dominant_sentiment"] == "negative" and theme["mentions"] > 5
        ]
        
        if negative_pct > 50 and concern_level == "critical":
            impact_level = "severe"
            risk_to_brand = "high"
        elif negative_pct > 35 or concern_level == "high":
            impact_level = "moderate"
            risk_to_brand = "medium"
        else:
            impact_level = "minimal"
            risk_to_brand = "low"
        
        return {
            "impact_level": impact_level,
            "risk_to_brand": risk_to_brand,
            "viral_risk": "high" if len(negative_themes) > 2 else "low",
            "negative_themes_at_risk": [t["theme"] for t in negative_themes],
            "churn_risk": "high" if negative_pct > 40 else "medium" if negative_pct > 25 else "low"
        }
    
    def _develop_communication_strategy(self, perception, sentiment_analysis, release_notes):
        """Develop communication strategy."""
        overall = perception["overall_perception"]
        
        if overall in ["highly_positive", "positive"]:
            strategy = {
                "approach": "amplify_success",
                "channels": ["social_media", "blog", "email"],
                "key_messages": [
                    f"New analytics feature achieving {perception['positive_sentiment_pct']:.0f}% positive reception",
                    "User adoption exceeding expectations",
                    "Highlighting customer success stories"
                ],
                "urgency": "low"
            }
        elif overall in ["negative", "concerning"]:
            strategy = {
                "approach": "damage_control",
                "channels": ["email", "in_app", "support"],
                "key_messages": [
                    "Acknowledge issues and user concerns",
                    "Communicate fixes and timeline",
                    "Provide workarounds and support resources"
                ],
                "urgency": "high"
            }
        else:
            strategy = {
                "approach": "balanced_communication",
                "channels": ["email", "blog"],
                "key_messages": [
                    "Highlight feature benefits and adoption",
                    "Address known issues transparently",
                    "Share improvement roadmap"
                ],
                "urgency": "medium"
            }
        
        return strategy
    
    def _generate_messaging_recommendations(self, sentiment_analysis, perception):
        """Generate messaging recommendations."""
        recommendations = []
        
        # Address negative themes
        for theme in sentiment_analysis["key_themes"]:
            if theme["dominant_sentiment"] == "negative" and theme["mentions"] > 5:
                recommendations.append({
                    "theme": theme["theme"],
                    "recommendation": f"Address {theme['theme']} concerns proactively",
                    "priority": "high"
                })
        
        # Amplify positive themes
        positive_themes = [
            theme for theme in sentiment_analysis["key_themes"]
            if theme["dominant_sentiment"] == "positive"
        ]
        if positive_themes:
            recommendations.append({
                "theme": "positive_features",
                "recommendation": f"Highlight success with {positive_themes[0]['theme']}",
                "priority": "medium"
            })
        
        return recommendations
    
    def _assess_social_readiness(self, sentiment_analysis):
        """Assess readiness for social media promotion."""
        positive_pct = sentiment_analysis["sentiment_breakdown"]["positive_pct"]
        negative_pct = sentiment_analysis["sentiment_breakdown"]["negative_pct"]
        
        if positive_pct > 60 and negative_pct < 20:
            return {
                "ready": True,
                "confidence": "high",
                "recommendation": "Proceed with promotional campaign"
            }
        elif negative_pct > 40:
            return {
                "ready": False,
                "confidence": "high",
                "recommendation": "Delay promotion until issues resolved"
            }
        else:
            return {
                "ready": False,
                "confidence": "medium",
                "recommendation": "Focus on targeted, controlled messaging"
            }
    
    def _generate_marketing_recommendation(self, perception, brand_impact):
        """Generate marketing recommendation."""
        if brand_impact["risk_to_brand"] == "high":
            decision = "PAUSE"
            rationale = "High brand risk - need to address perception before proceeding"
        elif perception["overall_perception"] in ["highly_positive", "positive"]:
            decision = "PROCEED_AND_AMPLIFY"
            rationale = "Strong positive perception - opportunity to capitalize"
        elif perception["overall_perception"] == "negative":
            decision = "ROLL_BACK"
            rationale = "Negative perception could cause lasting brand damage"
        else:
            decision = "PROCEED_WITH_CAREFUL_MESSAGING"
            rationale = "Mixed perception - require careful communication strategy"
        
        return {
            "decision": decision,
            "rationale": rationale,
            "brand_risk_level": brand_impact["risk_to_brand"]
        }
