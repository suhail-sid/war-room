"""Data Analyst Agent for war room system."""
from typing import Dict, Any
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import setup_logger

logger = setup_logger("analyst_agent")


class AnalystAgent:
    """Data Analyst Agent - Deep dive into metrics and quantitative assessment."""
    
    def __init__(self):
        """Initialize Analyst Agent."""
        self.role = "Data Analyst"
        self.focus_areas = ["metrics_trends", "anomaly_detection", "statistical_analysis"]
        logger.info("Analyst Agent initialized")
    
    def analyze(
        self,
        metrics: Dict[str, Any],
        feedback: Dict[str, Any],
        release_notes: Dict[str, Any],
        tools: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform quantitative analysis.
        
        Args:
            metrics: Metrics data
            feedback: User feedback data
            release_notes: Release information
            tools: Analysis tools
            
        Returns:
            Quantitative analysis results
        """
        logger.info("Analyst Agent starting deep-dive analysis...")
        
        # Comprehensive metrics analysis
        metrics_analysis = tools["metrics_analyzer"].analyze_metrics(metrics["metrics"])
        
        # Analyze key metrics individually
        key_metrics = [
            "crash_rate", "d7_retention", "api_latency_p95", 
            "payment_success_rate", "feature_adoption_rate"
        ]
        
        detailed_analysis = {}
        for metric in key_metrics:
            trend = tools["trend_detector"].detect_trends(metrics["metrics"], metric)
            comparison = tools["trend_detector"].compare_periods(metrics["metrics"], metric, days=3)
            
            detailed_analysis[metric] = {
                "trend": trend,
                "period_comparison": comparison,
                "aggregates": tools["metrics_analyzer"].aggregate_metrics(metrics["metrics"], metric)
            }
        
        # Statistical anomalies
        anomalies = self._identify_anomalies(metrics_analysis, detailed_analysis)
        
        # Correlation analysis
        correlations = self._analyze_correlations(metrics["metrics"])
        
        # Risk scoring
        risk_score = self._calculate_risk_score(detailed_analysis, anomalies)
        
        analysis = {
            "agent": self.role,
            "timestamp": metrics["metrics"][-1]["date"],
            "metrics_summary": metrics_analysis["summary"],
            "detailed_metrics_analysis": detailed_analysis,
            "anomalies": anomalies,
            "correlations": correlations,
            "risk_assessment": {
                "overall_risk_score": risk_score,
                "risk_level": self._categorize_risk(risk_score),
                "high_risk_metrics": [
                    m for m, data in detailed_analysis.items() 
                    if not data["period_comparison"].get("change", {}).get("is_improving", True)
                ]
            },
            "statistical_insights": self._generate_statistical_insights(detailed_analysis, anomalies),
            "recommendation": self._generate_analyst_recommendation(risk_score, anomalies)
        }
        
        logger.info(f"Analyst Agent analysis complete. Risk level: {analysis['risk_assessment']['risk_level']}")
        return analysis
    
    def _identify_anomalies(self, metrics_analysis, detailed_analysis):
        """Identify statistical anomalies."""
        anomalies = []
        
        # From general analysis
        anomalies.extend(metrics_analysis.get("anomalies", []))
        
        # Check for concerning trends
        for metric, data in detailed_analysis.items():
            trend = data["trend"]
            if trend["confidence"] == "high":
                if metric in ["crash_rate", "api_latency_p95", "support_tickets"]:
                    if trend["trend"] == "increasing" and abs(trend["percent_change"]) > 100:
                        anomalies.append({
                            "metric": metric,
                            "type": "accelerating_degradation",
                            "severity": "critical",
                            "change": trend["percent_change"]
                        })
                elif metric in ["d7_retention", "payment_success_rate"]:
                    if trend["trend"] == "decreasing" and abs(trend["percent_change"]) > 15:
                        anomalies.append({
                            "metric": metric,
                            "type": "significant_decline",
                            "severity": "high",
                            "change": trend["percent_change"]
                        })
        
        return anomalies
    
    def _analyze_correlations(self, metrics_data):
        """Analyze correlations between metrics."""
        correlations = []
        
        # Check crash rate vs retention
        crash_rates = [m["crash_rate"] for m in metrics_data]
        d7_retention = [m["d7_retention"] for m in metrics_data]
        
        if len(crash_rates) > 5:
            # Simple correlation check
            crash_increase = crash_rates[-1] > crash_rates[0]
            retention_decrease = d7_retention[-1] < d7_retention[0]
            
            if crash_increase and retention_decrease:
                correlations.append({
                    "metrics": ["crash_rate", "d7_retention"],
                    "relationship": "negative_correlation",
                    "observation": "Increasing crashes correlate with declining retention"
                })
        
        # Check latency vs support tickets
        latency = [m["api_latency_p95"] for m in metrics_data]
        tickets = [m["support_tickets"] for m in metrics_data]
        
        if latency[-1] > latency[0] * 1.5 and tickets[-1] > tickets[0] * 1.5:
            correlations.append({
                "metrics": ["api_latency_p95", "support_tickets"],
                "relationship": "positive_correlation",
                "observation": "Rising latency correlates with increased support tickets"
            })
        
        return correlations
    
    def _calculate_risk_score(self, detailed_analysis, anomalies):
        """Calculate overall risk score (0-100)."""
        risk_score = 0
        
        # Base risk from anomalies
        critical_anomalies = sum(1 for a in anomalies if a.get("severity") == "critical")
        high_anomalies = sum(1 for a in anomalies if a.get("severity") == "high")
        risk_score += critical_anomalies * 25 + high_anomalies * 15
        
        # Risk from non-improving metrics
        for metric, data in detailed_analysis.items():
            if not data["period_comparison"].get("change", {}).get("is_improving", True):
                if metric in ["crash_rate", "d7_retention"]:
                    risk_score += 20
                else:
                    risk_score += 10
        
        return min(risk_score, 100)
    
    def _categorize_risk(self, risk_score):
        """Categorize risk level."""
        if risk_score >= 70:
            return "CRITICAL"
        elif risk_score >= 50:
            return "HIGH"
        elif risk_score >= 30:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_statistical_insights(self, detailed_analysis, anomalies):
        """Generate data-driven insights."""
        insights = []
        
        # Trend insights
        increasing_metrics = [m for m, d in detailed_analysis.items() 
                             if d["trend"]["trend"] == "increasing"]
        decreasing_metrics = [m for m, d in detailed_analysis.items() 
                             if d["trend"]["trend"] == "decreasing"]
        
        if increasing_metrics:
            insights.append(f"Increasing trends detected in: {', '.join(increasing_metrics)}")
        if decreasing_metrics:
            insights.append(f"Decreasing trends detected in: {', '.join(decreasing_metrics)}")
        
        # Anomaly insights
        if anomalies:
            critical_count = sum(1 for a in anomalies if a.get("severity") == "critical")
            if critical_count > 0:
                insights.append(f"{critical_count} critical anomalies require immediate attention")
        
        return insights
    
    def _generate_analyst_recommendation(self, risk_score, anomalies):
        """Generate data-driven recommendation."""
        if risk_score >= 70:
            decision = "ROLL_BACK"
            rationale = "Critical risk level from quantitative analysis"
        elif risk_score >= 50:
            decision = "PAUSE"
            rationale = "High risk level - metrics show concerning trends"
        elif risk_score >= 30:
            decision = "PROCEED_WITH_CAUTION"
            rationale = "Medium risk - monitor closely"
        else:
            decision = "PROCEED"
            rationale = "Low risk - metrics within acceptable ranges"
        
        return {
            "decision": decision,
            "rationale": rationale,
            "risk_score": risk_score,
            "data_confidence": "high"
        }
