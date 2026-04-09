"""Risk/Critic Agent for war room system."""
from typing import Dict, Any, List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import setup_logger

logger = setup_logger("risk_agent")


class RiskAgent:
    """Risk/Critic Agent - Challenge assumptions and identify risks."""
    
    def __init__(self):
        """Initialize Risk Agent."""
        self.role = "Risk & Compliance Officer"
        self.focus_areas = ["risk_identification", "assumption_validation", "compliance"]
        logger.info("Risk Agent initialized")
    
    def analyze(
        self,
        metrics: Dict[str, Any],
        feedback: Dict[str, Any],
        release_notes: Dict[str, Any],
        tools: Dict[str, Any],
        other_analyses: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform risk analysis and challenge other agents' assumptions.
        
        Args:
            metrics: Metrics data
            feedback: User feedback data
            release_notes: Release information
            tools: Analysis tools
            other_analyses: Analyses from other agents
            
        Returns:
            Risk analysis results
        """
        logger.info("Risk Agent starting critical analysis...")
        
        # Identify risks
        technical_risks = self._identify_technical_risks(metrics, release_notes)
        business_risks = self._identify_business_risks(feedback, metrics)
        compliance_risks = self._identify_compliance_risks(metrics)
        
        # Challenge assumptions
        challenges = self._challenge_assumptions(other_analyses)
        
        # Aggregate risk register
        risk_register = self._create_risk_register(
            technical_risks,
            business_risks,
            compliance_risks
        )
        
        # Calculate overall risk profile
        risk_profile = self._calculate_risk_profile(risk_register)
        
        # Generate mitigation strategies
        mitigations = self._generate_mitigations(risk_register)
        
        # Contingency planning
        contingencies = self._develop_contingencies(risk_register, metrics)
        
        analysis = {
            "agent": self.role,
            "timestamp": metrics["metrics"][-1]["date"],
            "risk_register": risk_register,
            "risk_profile": risk_profile,
            "assumption_challenges": challenges,
            "mitigation_strategies": mitigations,
            "contingency_plans": contingencies,
            "red_flags": self._identify_red_flags(metrics, feedback, risk_register),
            "recommendation": self._generate_risk_recommendation(risk_profile, risk_register)
        }
        
        logger.info(f"Risk Agent analysis complete. Overall risk: {risk_profile['overall_risk_level']}")
        return analysis
    
    def _identify_technical_risks(self, metrics, release_notes):
        """Identify technical risks."""
        risks = []
        latest = metrics["metrics"][-1]
        known_issues = release_notes["release"]["known_issues"]
        
        # Crash rate risk
        if latest["crash_rate"] > 3.0:
            risks.append({
                "risk_id": "TECH-001",
                "category": "technical",
                "risk": "Critical crash rate",
                "impact": "High user churn and app store rating decline",
                "likelihood": "high",
                "severity": "critical",
                "current_value": latest["crash_rate"],
                "threshold": 2.0
            })
        
        # Performance risk
        if latest["api_latency_p95"] > 400:
            risks.append({
                "risk_id": "TECH-002",
                "category": "technical",
                "risk": "Performance degradation",
                "impact": "Poor user experience and potential SLA violations",
                "likelihood": "high",
                "severity": "high",
                "current_value": latest["api_latency_p95"],
                "threshold": 300
            })
        
        # Known issues risk
        medium_severity_issues = [i for i in known_issues if i["severity"] == "medium"]
        if len(medium_severity_issues) > 1:
            risks.append({
                "risk_id": "TECH-003",
                "category": "technical",
                "risk": "Multiple unresolved known issues",
                "impact": "Cumulative effect may cause major problems",
                "likelihood": "medium",
                "severity": "medium",
                "count": len(medium_severity_issues)
            })
        
        return risks
    
    def _identify_business_risks(self, feedback, metrics):
        """Identify business risks."""
        risks = []
        latest = metrics["metrics"][-1]
        
        # Retention risk
        if latest["d7_retention"] < 50:
            risks.append({
                "risk_id": "BUS-001",
                "category": "business",
                "risk": "Declining user retention",
                "impact": "Revenue loss and increased acquisition costs",
                "likelihood": "high",
                "severity": "critical",
                "current_value": latest["d7_retention"],
                "threshold": 50
            })
        
        # Payment risk
        if latest["payment_success_rate"] < 95:
            risks.append({
                "risk_id": "BUS-002",
                "category": "business",
                "risk": "Payment processing issues",
                "impact": "Direct revenue loss and customer frustration",
                "likelihood": "medium",
                "severity": "high",
                "current_value": latest["payment_success_rate"],
                "threshold": 95
            })
        
        # Support burden risk
        if latest["support_tickets"] > 300:
            risks.append({
                "risk_id": "BUS-003",
                "category": "business",
                "risk": "Support team overload",
                "impact": "Slower response times and customer dissatisfaction",
                "likelihood": "high",
                "severity": "medium",
                "current_value": latest["support_tickets"],
                "threshold": 200
            })
        
        return risks
    
    def _identify_compliance_risks(self, metrics):
        """Identify compliance and SLA risks."""
        risks = []
        latest = metrics["metrics"][-1]
        
        # SLA risk
        if latest["api_latency_p95"] > 500:
            risks.append({
                "risk_id": "COMP-001",
                "category": "compliance",
                "risk": "SLA breach risk",
                "impact": "Contractual penalties and customer compensation",
                "likelihood": "medium",
                "severity": "high",
                "current_value": latest["api_latency_p95"],
                "threshold": 500
            })
        
        return risks
    
    def _challenge_assumptions(self, other_analyses):
        """Challenge assumptions made by other agents."""
        challenges = []
        
        # Challenge PM optimism
        if "pm" in other_analyses:
            pm_rec = other_analyses["pm"].get("recommendation", {})
            if pm_rec.get("decision") == "PROCEED":
                adoption = other_analyses["pm"]["feature_adoption"]["current_rate"]
                if adoption < 25:
                    challenges.append({
                        "agent": "PM",
                        "assumption": "Feature adoption rate is sufficient",
                        "challenge": f"Adoption at {adoption:.1f}% may not sustain long-term",
                        "evidence": "Historical data shows features need >25% for viability"
                    })
        
        # Challenge analyst risk assessment
        if "analyst" in other_analyses:
            analyst_risk = other_analyses["analyst"]["risk_assessment"]["overall_risk_score"]
            if analyst_risk > 50:
                challenges.append({
                    "agent": "Analyst",
                    "assumption": "Quantitative risk assessment is complete",
                    "challenge": "Qualitative factors may increase actual risk",
                    "evidence": "User sentiment and brand impact not fully quantified"
                })
        
        # Challenge marketing optimism
        if "marketing" in other_analyses:
            marketing_rec = other_analyses["marketing"].get("recommendation", {})
            if "AMPLIFY" in marketing_rec.get("decision", ""):
                brand_risk = other_analyses["marketing"]["brand_impact"]["risk_to_brand"]
                if brand_risk != "low":
                    challenges.append({
                        "agent": "Marketing",
                        "assumption": "Safe to amplify messaging",
                        "challenge": "Brand risk may be underestimated",
                        "evidence": f"Brand risk level is {brand_risk}"
                    })
        
        return challenges
    
    def _create_risk_register(self, technical_risks, business_risks, compliance_risks):
        """Create comprehensive risk register."""
        all_risks = technical_risks + business_risks + compliance_risks
        
        # Sort by severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        all_risks.sort(key=lambda x: severity_order.get(x["severity"], 4))
        
        return all_risks
    
    def _calculate_risk_profile(self, risk_register):
        """Calculate overall risk profile."""
        if not risk_register:
            return {
                "overall_risk_level": "LOW",
                "risk_score": 0,
                "critical_risks": 0,
                "high_risks": 0,
                "medium_risks": 0
            }
        
        critical_count = sum(1 for r in risk_register if r["severity"] == "critical")
        high_count = sum(1 for r in risk_register if r["severity"] == "high")
        medium_count = sum(1 for r in risk_register if r["severity"] == "medium")
        
        # Calculate risk score
        risk_score = (critical_count * 40) + (high_count * 25) + (medium_count * 10)
        
        if critical_count > 0 or risk_score > 70:
            overall_level = "CRITICAL"
        elif high_count > 1 or risk_score > 50:
            overall_level = "HIGH"
        elif risk_score > 30:
            overall_level = "MEDIUM"
        else:
            overall_level = "LOW"
        
        return {
            "overall_risk_level": overall_level,
            "risk_score": min(risk_score, 100),
            "critical_risks": critical_count,
            "high_risks": high_count,
            "medium_risks": medium_count,
            "total_risks": len(risk_register)
        }
    
    def _generate_mitigations(self, risk_register):
        """Generate mitigation strategies for identified risks."""
        mitigations = []
        
        for risk in risk_register:
            if risk["severity"] in ["critical", "high"]:
                mitigation = {
                    "risk_id": risk["risk_id"],
                    "risk": risk["risk"],
                    "strategy": self._get_mitigation_strategy(risk),
                    "timeline": "immediate" if risk["severity"] == "critical" else "24-48 hours",
                    "owner": self._assign_owner(risk["category"])
                }
                mitigations.append(mitigation)
        
        return mitigations
    
    def _get_mitigation_strategy(self, risk):
        """Get specific mitigation strategy for a risk."""
        if "crash" in risk["risk"].lower():
            return "Deploy hotfix for crash issues, implement additional error handling"
        elif "performance" in risk["risk"].lower() or "latency" in risk["risk"].lower():
            return "Optimize queries, implement caching, scale infrastructure"
        elif "retention" in risk["risk"].lower():
            return "Improve onboarding, address top user complaints, enhance UX"
        elif "payment" in risk["risk"].lower():
            return "Fix payment gateway issues, add retry logic, improve error messages"
        else:
            return "Investigate root cause and implement corrective actions"
    
    def _assign_owner(self, category):
        """Assign risk owner based on category."""
        owners = {
            "technical": "Engineering Team",
            "business": "Product Team",
            "compliance": "Compliance Officer"
        }
        return owners.get(category, "Cross-functional Team")
    
    def _develop_contingencies(self, risk_register, metrics):
        """Develop contingency plans."""
        contingencies = []
        
        critical_risks = [r for r in risk_register if r["severity"] == "critical"]
        
        if critical_risks:
            contingencies.append({
                "trigger": "If critical issues not resolved in 24 hours",
                "action": "Execute rollback to previous stable version",
                "responsibility": "Engineering Lead"
            })
        
        if metrics["metrics"][-1]["crash_rate"] > 4.0:
            contingencies.append({
                "trigger": "If crash rate exceeds 4.5%",
                "action": "Immediate rollback and post-mortem",
                "responsibility": "CTO"
            })
        
        if metrics["metrics"][-1]["support_tickets"] > 350:
            contingencies.append({
                "trigger": "If support tickets exceed 400",
                "action": "Deploy emergency support team and create self-service resources",
                "responsibility": "Support Manager"
            })
        
        return contingencies
    
    def _identify_red_flags(self, metrics, feedback, risk_register):
        """Identify immediate red flags."""
        red_flags = []
        latest = metrics["metrics"][-1]
        
        if latest["crash_rate"] > 4.0:
            red_flags.append("🚩 CRITICAL: Crash rate above emergency threshold")
        
        if latest["d7_retention"] < 48:
            red_flags.append("🚩 CRITICAL: Retention below sustainable level")
        
        critical_risks = [r for r in risk_register if r["severity"] == "critical"]
        if len(critical_risks) > 2:
            red_flags.append(f"🚩 CRITICAL: {len(critical_risks)} critical risks identified")
        
        return red_flags
    
    def _generate_risk_recommendation(self, risk_profile, risk_register):
        """Generate risk-based recommendation."""
        overall_level = risk_profile["overall_risk_level"]
        critical_count = risk_profile["critical_risks"]
        
        if overall_level == "CRITICAL" or critical_count > 1:
            decision = "IMMEDIATE_ROLLBACK"
            rationale = "Critical risks pose unacceptable threat to business"
            actions = ["Execute rollback immediately", "Form incident response team", "Communicate to stakeholders"]
        elif overall_level == "HIGH":
            decision = "PAUSE_AND_MITIGATE"
            rationale = "High risks require mitigation before proceeding"
            actions = ["Pause rollout", "Implement mitigation strategies", "Re-assess after 48 hours"]
        elif overall_level == "MEDIUM":
            decision = "PROCEED_WITH_MONITORING"
            rationale = "Manageable risks with proper monitoring"
            actions = ["Continue with enhanced monitoring", "Prepare rollback plan", "Daily risk reviews"]
        else:
            decision = "PROCEED"
            rationale = "Risk profile within acceptable parameters"
            actions = ["Continue normal operations", "Standard monitoring"]
        
        return {
            "decision": decision,
            "rationale": rationale,
            "confidence": "high",
            "required_actions": actions,
            "review_frequency": "every 6 hours" if overall_level in ["CRITICAL", "HIGH"] else "daily"
        }
