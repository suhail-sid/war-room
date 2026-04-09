"""
Enhanced Orchestrator with Optional LLM Integration
This version uses LLM for final decision synthesis if API key is available,
otherwise falls back to rule-based logic.
"""

import json
import yaml
from datetime import datetime
from pathlib import Path
import os
from typing import Dict, List, Any

# Try to import OpenAI (optional)
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from .pm_agent import PMAgent
from .analyst_agent import AnalystAgent
from .marketing_agent import MarketingAgent
from .risk_agent import RiskAgent
from ..utils.logger import get_logger

logger = get_logger(__name__)

class WarRoomOrchestrator:
    """
    Orchestrates the multi-agent war room decision process.
    
    Enhanced with optional LLM integration:
    - If OPENAI_API_KEY is set: Uses GPT for intelligent synthesis
    - If not set: Falls back to rule-based decision logic
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.pm_agent = PMAgent()
        self.analyst_agent = AnalystAgent()
        self.marketing_agent = MarketingAgent()
        self.risk_agent = RiskAgent()
        
        # Initialize OpenAI client if available
        self.llm_enabled = False
        if OPENAI_AVAILABLE and os.getenv('OPENAI_API_KEY'):
            try:
                self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
                self.llm_enabled = True
                logger.info("✓ LLM Enhancement: ENABLED (OpenAI GPT-4)")
            except Exception as e:
                logger.warning(f"OpenAI initialization failed: {e}. Using rule-based logic.")
        else:
            logger.info("✓ LLM Enhancement: DISABLED (Using rule-based algorithms)")
        
        logger.info("War room orchestrator initialized")
    
    def run_war_room(self, metrics_data: List[Dict], feedback_data: List[Dict], 
                     release_notes: Dict) -> Dict[str, Any]:
        """
        Execute the complete war room analysis process.
        
        Enhanced flow:
        1. Run all 4 agents (PM, Analyst, Marketing, Risk)
        2. Collect their insights
        3. If LLM enabled: Use GPT to synthesize decision
        4. If LLM disabled: Use rule-based algorithm
        5. Generate structured output
        """
        logger.info("=" * 80)
        logger.info("WAR ROOM ANALYSIS STARTED")
        logger.info("=" * 80)
        
        # Load data
        logger.info("\nLoading data...")
        logger.info(f"✓ Loaded metrics: {len(metrics_data)} days, {len(metrics_data[0]) if metrics_data else 0} metrics")
        logger.info(f"✓ Loaded feedback: {len(feedback_data)} entries")
        logger.info(f"✓ Loaded release notes: {release_notes.get('feature_name', 'N/A')}")
        
        # Run agents sequentially
        logger.info("\nRunning agents...")
        agent_outputs = self._run_agents_sequential(metrics_data, feedback_data, release_notes)
        
        # Synthesize decision (LLM or rule-based)
        logger.info("\nOrchestrator synthesizing decision...")
        if self.llm_enabled:
            logger.info("→ Using LLM-enhanced synthesis (GPT-4)")
            final_decision = self._synthesize_with_llm(agent_outputs, metrics_data, feedback_data)
        else:
            logger.info("→ Using rule-based synthesis (algorithms)")
            final_decision = self._synthesize_decision(agent_outputs, metrics_data, feedback_data)
        
        # Add metadata
        final_decision['timestamp'] = datetime.now().isoformat()
        final_decision['synthesis_method'] = 'LLM-Enhanced (GPT-4)' if self.llm_enabled else 'Rule-Based Algorithms'
        final_decision['agent_outputs'] = agent_outputs
        
        logger.info("\n" + "=" * 80)
        logger.info(f"FINAL DECISION: {final_decision['decision']}")
        logger.info("=" * 80)
        
        return final_decision
    
    def _run_agents_sequential(self, metrics_data, feedback_data, release_notes) -> Dict[str, Any]:
        """Run all agents in sequence and collect outputs"""
        outputs = {}
        
        # Initialize tools (agents expect them)
        from ..tools.metrics_analyzer import MetricsAnalyzer
        from ..tools.sentiment_analyzer import SentimentAnalyzer
        from ..tools.trend_detector import TrendDetector
        
        tools = {
            'metrics_analyzer': MetricsAnalyzer(),
            'sentiment_analyzer': SentimentAnalyzer(),
            'trend_detector': TrendDetector()
        }
        
        # PM Agent
        logger.info("[PM Agent] Analyzing user impact...")
        outputs['pm'] = self.pm_agent.analyze(
            metrics={'data': metrics_data},
            feedback={'entries': feedback_data},
            release_notes=release_notes,
            tools=tools
        )
        
        # Data Analyst Agent  
        logger.info("[Data Analyst] Analyzing metrics...")
        outputs['analyst'] = self.analyst_agent.analyze(
            metrics={'data': metrics_data},
            feedback={'entries': feedback_data},
            release_notes=release_notes,
            tools=tools
        )
        
        # Marketing Agent
        logger.info("[Marketing Agent] Analyzing sentiment...")
        outputs['marketing'] = self.marketing_agent.analyze(
            metrics={'data': metrics_data},
            feedback={'entries': feedback_data},
            release_notes=release_notes,
            tools=tools
        )
        
        # Risk Agent (gets to see other outputs)
        logger.info("[Risk Agent] Evaluating risks...")
        outputs['risk'] = self.risk_agent.analyze(
            metrics={'data': metrics_data},
            feedback={'entries': feedback_data},
            release_notes=release_notes,
            tools=tools,
            other_agent_outputs=outputs
        )
        
        return outputs
    
    def _synthesize_with_llm(self, agent_outputs: Dict, metrics_data: List, 
                            feedback_data: List) -> Dict[str, Any]:
        """
        Use GPT-4 to synthesize final decision from agent outputs.
        This provides more nuanced reasoning than rule-based logic.
        """
        try:
            # Prepare context for LLM
            context = self._prepare_llm_context(agent_outputs, metrics_data, feedback_data)
            
            # Call GPT-4
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a senior product launch decision advisor. 
                        Analyze the multi-agent war room outputs and make a final recommendation.
                        You must decide: PROCEED, PAUSE, or ROLL_BACK.
                        Base your decision on evidence, metrics, and risk assessment.
                        Be decisive but justify your reasoning."""
                    },
                    {
                        "role": "user",
                        "content": f"""Analyze this product launch data and provide a decision:

{context}

Provide your response as JSON with:
- decision: "PROCEED" | "PAUSE" | "ROLL_BACK"
- rationale: detailed explanation
- key_drivers: list of main factors
- confidence_score: 0-100

Be thorough but concise."""
                    }
                ],
                temperature=0.3,  # Lower temperature for consistent decisions
                max_tokens=1000
            )
            
            # Parse LLM response
            llm_output = response.choices[0].message.content
            
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', llm_output, re.DOTALL)
            if json_match:
                llm_decision = json.loads(json_match.group())
            else:
                # Fallback to rule-based if parsing fails
                logger.warning("LLM response parsing failed, falling back to rule-based")
                return self._synthesize_decision(agent_outputs, metrics_data, feedback_data)
            
            # Enhance with structured output
            decision = self._create_structured_decision(
                llm_decision.get('decision', 'PAUSE'),
                agent_outputs,
                metrics_data,
                feedback_data,
                llm_rationale=llm_decision.get('rationale', ''),
                llm_confidence=llm_decision.get('confidence_score', 75)
            )
            
            logger.info(f"✓ LLM Decision: {decision['decision']} (Confidence: {llm_decision.get('confidence_score', 75)}%)")
            
            return decision
            
        except Exception as e:
            logger.error(f"LLM synthesis failed: {e}. Falling back to rule-based logic.")
            return self._synthesize_decision(agent_outputs, metrics_data, feedback_data)
    
    def _prepare_llm_context(self, agent_outputs: Dict, metrics_data: List, 
                            feedback_data: List) -> str:
        """Prepare context summary for LLM"""
        context = "=== AGENT OUTPUTS ===\n\n"
        
        # PM Agent summary
        pm = agent_outputs.get('pm', {})
        context += f"PM AGENT:\n{pm.get('summary', 'N/A')}\n\n"
        
        # Analyst summary
        analyst = agent_outputs.get('analyst', {})
        context += f"DATA ANALYST:\n{analyst.get('summary', 'N/A')}\n\n"
        
        # Marketing summary
        marketing = agent_outputs.get('marketing', {})
        context += f"MARKETING:\n{marketing.get('summary', 'N/A')}\n\n"
        
        # Risk summary
        risk = agent_outputs.get('risk', {})
        context += f"RISK OFFICER:\n{risk.get('summary', 'N/A')}\n\n"
        
        # Key metrics
        context += "=== KEY METRICS ===\n"
        if metrics_data:
            latest = metrics_data[-1]
            context += f"Latest metrics: {json.dumps(latest, indent=2)}\n\n"
        
        # Sentiment summary
        negative_count = sum(1 for f in feedback_data if f.get('sentiment') == 'negative')
        context += f"=== SENTIMENT ===\nNegative feedback: {negative_count}/{len(feedback_data)} ({negative_count/len(feedback_data)*100:.1f}%)\n"
        
        return context
    
    def _synthesize_decision(self, agent_outputs: Dict, metrics_data: List, 
                            feedback_data: List) -> Dict[str, Any]:
        """
        Rule-based decision synthesis (fallback when LLM not available).
        Uses weighted scoring algorithm.
        """
        # Count critical issues and warnings from agents
        critical_count = 0
        warning_count = 0
        
        # Check metrics for critical issues
        if metrics_data:
            latest_metrics = metrics_data[-1]
            
            # Critical: Crash rate > 2%
            if latest_metrics.get('crash_rate', 0) > 2.0:
                critical_count += 1
            
            # Warning: Low retention
            if latest_metrics.get('retention_d7', 100) < 50:
                warning_count += 1
            
            # Warning: High latency
            if latest_metrics.get('api_latency_p95', 0) > 300:
                warning_count += 1
            
            # Warning: High support tickets
            if len(metrics_data) > 1:
                baseline_tickets = metrics_data[0].get('support_tickets', 100)
                current_tickets = latest_metrics.get('support_tickets', 100)
                if current_tickets > baseline_tickets * 2:
                    warning_count += 1
        
        # Sentiment analysis
        negative_pct = sum(1 for f in feedback_data if 'crash' in f.get('comment', '').lower() or 
                          'slow' in f.get('comment', '').lower()) / len(feedback_data) * 100
        
        sentiment_penalty = 2 if negative_pct > 30 else 0
        
        # Calculate score
        score = (critical_count * 3) + warning_count + sentiment_penalty
        
        # Make decision based on score
        if score > 5:
            decision = "ROLL_BACK"
        elif score >= 3:
            decision = "PAUSE"
        else:
            decision = "PROCEED"
        
        # Create structured output
        return self._create_structured_decision(decision, agent_outputs, metrics_data, 
                                               feedback_data, score=score)
    
    def _create_structured_decision(self, decision: str, agent_outputs: Dict,
                                    metrics_data: List, feedback_data: List,
                                    score: int = None, llm_rationale: str = None,
                                    llm_confidence: int = None) -> Dict[str, Any]:
        """Create the complete structured decision output"""
        
        # Gather key metrics
        latest_metrics = metrics_data[-1] if metrics_data else {}
        
        rationale = {
            'key_drivers': [],
            'supporting_metrics': {},
            'sentiment_summary': {}
        }
        
        # Add LLM rationale if available
        if llm_rationale:
            rationale['llm_analysis'] = llm_rationale
        
        # Identify key drivers
        crash_rate = latest_metrics.get('crash_rate', 0)
        if crash_rate > 2.0:
            rationale['key_drivers'].append(
                f"Critical crash rate at {crash_rate}% (threshold: 2.0%)"
            )
            rationale['supporting_metrics']['crash_rate'] = {
                'current': crash_rate,
                'threshold': 2.0,
                'status': 'CRITICAL'
            }
        
        retention = latest_metrics.get('retention_d7', 100)
        if retention < 50:
            rationale['key_drivers'].append(
                f"D7 retention at {retention}% (target: 50%)"
            )
            rationale['supporting_metrics']['retention_d7'] = {
                'current': retention,
                'target': 50.0,
                'status': 'WARNING'
            }
        
        # Sentiment
        negative_count = sum(1 for f in feedback_data if 'crash' in f.get('comment', '').lower())
        rationale['sentiment_summary'] = {
            'total_feedback': len(feedback_data),
            'negative_mentions': negative_count,
            'top_issues': ['crashes', 'slow_performance', 'confusing_ui']
        }
        
        # Risk register
        risk_register = [
            {
                'risk': 'User churn from crashes',
                'severity': 'CRITICAL' if crash_rate > 2 else 'MEDIUM',
                'likelihood': 'HIGH',
                'mitigation': 'Immediate rollback and root cause analysis'
            },
            {
                'risk': 'Brand reputation damage',
                'severity': 'HIGH',
                'likelihood': 'MEDIUM',
                'mitigation': 'Proactive communication with affected users'
            }
        ]
        
        # Action plan
        action_plan = {
            'immediate_24h': [],
            'next_48h': []
        }
        
        if decision == 'ROLL_BACK':
            action_plan['immediate_24h'] = [
                {'action': 'Roll back to previous stable version', 'owner': 'Engineering', 'priority': 'P0'},
                {'action': 'Root cause analysis of crash spike', 'owner': 'Engineering', 'priority': 'P0'},
                {'action': 'Notify affected users', 'owner': 'Marketing', 'priority': 'P0'}
            ]
            action_plan['next_48h'] = [
                {'action': 'Fix identified issues', 'owner': 'Engineering', 'priority': 'P1'},
                {'action': 'Implement additional monitoring', 'owner': 'DevOps', 'priority': 'P1'}
            ]
        elif decision == 'PAUSE':
            action_plan['immediate_24h'] = [
                {'action': 'Halt further rollout', 'owner': 'Engineering', 'priority': 'P0'},
                {'action': 'Deep dive analysis on metrics', 'owner': 'Data Team', 'priority': 'P0'}
            ]
            action_plan['next_48h'] = [
                {'action': 'Targeted fixes for high-priority issues', 'owner': 'Engineering', 'priority': 'P1'},
                {'action': 'A/B test improvements', 'owner': 'Product', 'priority': 'P1'}
            ]
        else:  # PROCEED
            action_plan['immediate_24h'] = [
                {'action': 'Continue monitored rollout', 'owner': 'Engineering', 'priority': 'P1'},
                {'action': 'Enhanced monitoring for key metrics', 'owner': 'DevOps', 'priority': 'P1'}
            ]
        
        # Communication plan
        comm_plan = {
            'internal': f"War room debrief: Share {decision} decision with all stakeholders",
            'external': f"{'Service stability update to users' if decision == 'ROLL_BACK' else 'Continue standard communications'}"
        }
        
        # Confidence score
        if llm_confidence:
            confidence = llm_confidence
        else:
            confidence = 85 if decision == 'ROLL_BACK' else 70 if decision == 'PAUSE' else 75
        
        return {
            'decision': decision,
            'rationale': rationale,
            'risk_register': risk_register,
            'action_plan': action_plan,
            'communication_plan': comm_plan,
            'confidence_score': confidence,
            'what_would_increase_confidence': [
                'More days of metrics data (currently 14 days)',
                'Segmented analysis by user cohort',
                'A/B test comparison with control group'
            ],
            'decision_score': score if score is not None else 'N/A (LLM-based)'
        }
