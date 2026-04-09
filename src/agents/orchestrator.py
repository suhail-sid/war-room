"""Orchestrator for coordinating all war room agents."""
import json
import yaml
from datetime import datetime
from typing import Dict, Any
import sys
import os

# Try to import OpenAI (optional)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.pm_agent import PMAgent
from agents.analyst_agent import AnalystAgent
from agents.marketing_agent import MarketingAgent
from agents.risk_agent import RiskAgent
from utils.logger import setup_logger
from tools import metrics_analyzer, sentiment_analyzer, trend_detector

logger = setup_logger("orchestrator")


class Orchestrator:
    """Orchestrates the multi-agent war room decision process."""
    
    def __init__(self):
        """Initialize orchestrator and all agents."""
        logger.info("Initializing War Room Orchestrator...")
        
        # Check for LLM capability
        self.llm_enabled = False
        if OPENAI_AVAILABLE and os.getenv('OPENAI_API_KEY'):
            try:
                self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
                self.llm_enabled = True
                logger.info("âœ“ LLM Enhancement: ENABLED (OpenAI GPT-4)")
            except Exception as e:
                logger.info(f"âœ“ LLM Enhancement: DISABLED ({e})")
        else:
            logger.info("âœ“ LLM Enhancement: DISABLED (Using rule-based algorithms)")
        
        self.agents = {
            "pm": PMAgent(),
            "analyst": AnalystAgent(),
"pm": PMAgent(),
            "analyst": AnalystAgent(),
            "marketing": MarketingAgent(),
            "risk": RiskAgent()
        }
        
        self.tools = {
            "metrics_analyzer": metrics_analyzer,
            "sentiment_analyzer": sentiment_analyzer,
            "trend_detector": trend_detector
        }
        
        logger.info("All agents initialized successfully")
    
    def load_data(self, metrics_path, feedback_path, release_notes_path):
        """Load all data files."""
        logger.info("Loading data files...")
        
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
        with open(feedback_path, 'r') as f:
            feedback = json.load(f)
        with open(release_notes_path, 'r') as f:
            release_notes = json.load(f)
        
        logger.info(f"Loaded {len(metrics['metrics'])} days of metrics")
        logger.info(f"Loaded {len(feedback['feedback'])} feedback entries")
        logger.info(f"Loaded release notes for v{release_notes['release']['version']}")
        
        return metrics, feedback, release_notes
    
    def run_war_room(self, metrics_path="src/data/metrics.json", 
                     feedback_path="src/data/feedback.json",
                     release_notes_path="src/data/release_notes.json"):
        """
        Run the complete war room analysis process.
        
        Returns:
            Dictionary with final decision and all analyses
        """
        logger.info("=" * 60)
        logger.info("WAR ROOM SESSION STARTED")
        logger.info("=" * 60)
        
        # Load data
        metrics, feedback, release_notes = self.load_data(
            metrics_path, feedback_path, release_notes_path
        )
        
        # Phase 1: Individual agent analyses
        logger.info("\nPhase 1: Running individual agent analyses...")
        analyses = {}
        
        logger.info("\n--- Product Manager Agent ---")
        analyses["pm"] = self.agents["pm"].analyze(
            metrics, feedback, release_notes, self.tools
        )
        
        logger.info("\n--- Data Analyst Agent ---")
        analyses["analyst"] = self.agents["analyst"].analyze(
            metrics, feedback, release_notes, self.tools
        )
        
        logger.info("\n--- Marketing Agent ---")
        analyses["marketing"] = self.agents["marketing"].analyze(
            metrics, feedback, release_notes, self.tools
        )
        
        logger.info("\n--- Risk/Critic Agent ---")
        analyses["risk"] = self.agents["risk"].analyze(
            metrics, feedback, release_notes, self.tools, analyses
        )
        
        # Phase 2: Synthesize decision
        logger.info("\nPhase 2: Synthesizing final decision...")
        final_decision = self._synthesize_decision(analyses, metrics, feedback, release_notes)
        
        logger.info("\n" + "=" * 60)
        logger.info(f"FINAL DECISION: {final_decision['decision']}")
        logger.info("=" * 60)
        
        return final_decision
    
    def _synthesize_decision(self, analyses, metrics, feedback, release_notes):
        """Synthesize all agent analyses into final decision."""
        logger.info("Synthesizing inputs from all agents...")
        
        # Collect recommendations
        recommendations = {
            "pm": analyses["pm"]["recommendation"]["decision"],
            "analyst": analyses["analyst"]["recommendation"]["decision"],
            "marketing": analyses["marketing"]["recommendation"]["decision"],
            "risk": analyses["risk"]["recommendation"]["decision"]
        }
        
        logger.info(f"Agent recommendations: {recommendations}")
        
        # Decision logic with weighted voting
        decision_scores = {"PROCEED": 0, "PAUSE": 0, "ROLL_BACK": 0}
        
        # Risk agent has highest weight
        risk_decision = recommendations["risk"]
        if "ROLLBACK" in risk_decision or "ROLL_BACK" in risk_decision:
            decision_scores["ROLL_BACK"] += 3
        elif "PAUSE" in risk_decision:
            decision_scores["PAUSE"] += 3
        else:
            decision_scores["PROCEED"] += 2
        
        # Other agents
        for agent in ["pm", "analyst", "marketing"]:
            rec = recommendations[agent]
            if "PROCEED" in rec:
                decision_scores["PROCEED"] += 1
            elif "PAUSE" in rec:
                decision_scores["PAUSE"] += 1
            elif "ROLL_BACK" in rec or "ROLLBACK" in rec:
                decision_scores["ROLL_BACK"] += 1
        
        # Final decision is highest score
        final_decision_type = max(decision_scores, key=decision_scores.get)
        
        # Build comprehensive output
        latest_metrics = metrics["metrics"][-1]
        
        decision = {
            "decision": final_decision_type,
            "timestamp": datetime.now().isoformat(),
            "release_version": release_notes["release"]["version"],
            "decision_rationale": self._generate_rationale(
                final_decision_type, analyses, latest_metrics
            ),
            "confidence_score": self._calculate_confidence(analyses, decision_scores),
            "risk_level": analyses["risk"]["risk_profile"]["overall_risk_level"],
            "agent_recommendations": recommendations,
            "key_metrics": {
                "crash_rate": latest_metrics["crash_rate"],
                "d7_retention": latest_metrics["d7_retention"],
                "api_latency_p95": latest_metrics["api_latency_p95"],
                "feature_adoption_rate": latest_metrics["feature_adoption_rate"],
                "payment_success_rate": latest_metrics["payment_success_rate"]
            },
            "risk_register": analyses["risk"]["risk_register"],
            "critical_issues": self._extract_critical_issues(analyses),
            "action_plan": self._generate_action_plan(final_decision_type, analyses),
            "communication_plan": analyses["marketing"]["communication_strategy"],
            "mitigation_strategies": analyses["risk"]["mitigation_strategies"],
            "contingency_plans": analyses["risk"]["contingency_plans"],
            "detailed_analyses": {
                "product_management": analyses["pm"],
                "data_analysis": analyses["analyst"],
                "marketing": analyses["marketing"],
                "risk_assessment": analyses["risk"]
            }
        }
        
        return decision
    
    def _generate_rationale(self, decision, analyses, latest_metrics):
        """Generate rationale for the decision."""
        rationale_parts = []
        
        if decision == "ROLL_BACK":
            rationale_parts.append("Critical issues detected that pose unacceptable risk.")
            if latest_metrics["crash_rate"] > 3.5:
                rationale_parts.append(f"Crash rate at {latest_metrics['crash_rate']}% exceeds emergency threshold.")
            if latest_metrics["d7_retention"] < 48:
                rationale_parts.append(f"D7 retention at {latest_metrics['d7_retention']}% below sustainable level.")
            
        elif decision == "PAUSE":
            rationale_parts.append("Significant concerns require resolution before full rollout.")
            if len(analyses["risk"]["risk_register"]) > 2:
                rationale_parts.append(f"{len(analyses['risk']['risk_register'])} risks identified requiring mitigation.")
            
        else:  # PROCEED
            rationale_parts.append("Metrics and feedback support proceeding with deployment.")
            if latest_metrics["feature_adoption_rate"] > 25:
                rationale_parts.append(f"Feature adoption at {latest_metrics['feature_adoption_rate']}% exceeds target.")
        
        return " ".join(rationale_parts)
    
    def _calculate_confidence(self, analyses, decision_scores):
        """Calculate confidence score 0-1."""
        # Check agreement among agents
        max_score = max(decision_scores.values())
        total_score = sum(decision_scores.values())
        agreement = max_score / total_score if total_score > 0 else 0.5
        
        # Check risk level
        risk_level = analyses["risk"]["risk_profile"]["overall_risk_level"]
        risk_confidence = {
            "CRITICAL": 0.95,
            "HIGH": 0.85,
            "MEDIUM": 0.70,
            "LOW": 0.60
        }.get(risk_level, 0.70)
        
        # Average
        confidence = (agreement + risk_confidence) / 2
        return round(confidence, 2)
    
    def _extract_critical_issues(self, analyses):
        """Extract list of critical issues."""
        issues = []
        
        # From risk register
        for risk in analyses["risk"]["risk_register"]:
            if risk["severity"] in ["critical", "high"]:
                issues.append({
                    "issue": risk["risk"],
                    "severity": risk["severity"],
                    "category": risk["category"]
                })
        
        # From PM analysis
        if "critical_issues" in analyses["pm"]["recommendation"]:
            for issue in analyses["pm"]["recommendation"]["critical_issues"]:
                if issue not in [i["issue"] for i in issues]:
                    issues.append({
                        "issue": issue,
                        "severity": "high",
                        "category": "product"
                    })
        
        return issues
    
    def _generate_action_plan(self, decision, analyses):
        """Generate specific action plan."""
        actions = []
        
        if decision == "ROLL_BACK":
            actions.extend([
                {"action": "Execute immediate rollback to previous stable version", "priority": "critical", "owner": "Engineering", "timeline": "Immediate"},
                {"action": "Form incident response team", "priority": "critical", "owner": "Leadership", "timeline": "0-2 hours"},
                {"action": "Communicate to all stakeholders", "priority": "critical", "owner": "Communications", "timeline": "0-4 hours"},
                {"action": "Conduct post-mortem analysis", "priority": "high", "owner": "Engineering", "timeline": "24 hours"}
            ])
        
        elif decision == "PAUSE":
            actions.extend([
                {"action": "Pause rollout to additional users", "priority": "high", "owner": "Product", "timeline": "Immediate"},
                {"action": "Deploy hotfixes for critical bugs", "priority": "high", "owner": "Engineering", "timeline": "24-48 hours"},
                {"action": "Optimize performance issues", "priority": "high", "owner": "Engineering", "timeline": "48-72 hours"},
                {"action": "Improve user onboarding/UX", "priority": "medium", "owner": "Design", "timeline": "1 week"},
                {"action": "Re-assess metrics and decide", "priority": "high", "owner": "Product", "timeline": "72 hours"}
            ])
        
        else:  # PROCEED
            actions.extend([
                {"action": "Continue monitored rollout", "priority": "medium", "owner": "Product", "timeline": "Ongoing"},
                {"action": "Enhanced monitoring and alerting", "priority": "high", "owner": "Engineering", "timeline": "Immediate"},
                {"action": "Daily metric reviews", "priority": "medium", "owner": "Product", "timeline": "Daily"},
                {"action": "Prepare rollback procedures", "priority": "medium", "owner": "Engineering", "timeline": "24 hours"}
            ])
        
        # Add mitigation actions for risks
        for mitigation in analyses["risk"]["mitigation_strategies"]:
            actions.append({
                "action": mitigation["strategy"],
                "priority": "high" if mitigation["timeline"] == "immediate" else "medium",
                "owner": mitigation["owner"],
                "timeline": mitigation["timeline"]
            })
        
        return actions
    
    def save_decision(self, decision, output_dir="output"):
        """Save decision to JSON and YAML files."""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save JSON
        json_path = os.path.join(output_dir, "decision.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(decision, f, indent=2)
        logger.info(f"Decision saved to {json_path}")
        
        # Save YAML
        yaml_path = os.path.join(output_dir, "decision.yaml")
        with open(yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(decision, f, default_flow_style=False, sort_keys=False)
        logger.info(f"Decision saved to {yaml_path}")
        
        return json_path, yaml_path
