"""Main entry point for War Room System."""
import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator import Orchestrator
from utils.logger import logger
from utils.config import config


def print_banner():
    """Print welcome banner."""
    print("\n" + "=" * 70)
    print(" MULTI-AGENT WAR ROOM SYSTEM ".center(70, "="))
    print("=" * 70)
    print(f" Session: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(70))
    print("=" * 70 + "\n")


def print_summary(decision):
    """Print decision summary."""
    print("\n" + "=" * 70)
    print(" DECISION SUMMARY ".center(70, "="))
    print("=" * 70)
    print(f"\n  Decision: {decision['decision']}")
    print(f"  Confidence: {decision['confidence_score'] * 100:.0f}%")
    print(f"  Risk Level: {decision['risk_level']}")
    print(f"\n  Rationale:")
    print(f"  {decision['decision_rationale']}")
    print(f"\n  Critical Metrics:")
    for metric, value in decision['key_metrics'].items():
        print(f"    - {metric}: {value}")
    print(f"\n  Critical Issues: {len(decision['critical_issues'])}")
    for issue in decision['critical_issues'][:3]:
        print(f"    - [{issue['severity'].upper()}] {issue['issue']}")
    print(f"\n  Action Plan: {len(decision['action_plan'])} actions")
    for action in decision['action_plan'][:5]:
        print(f"    - [{action['priority'].upper()}] {action['action']}")
    print("\n" + "=" * 70 + "\n")


def main():
    """Main execution function."""
    try:
        print_banner()
        
        # Initialize orchestrator
        logger.info("Initializing War Room Orchestrator...")
        orchestrator = Orchestrator()
        
        # Run war room analysis
        logger.info("Starting war room analysis...")
        decision = orchestrator.run_war_room()
        
        # Save results
        logger.info("Saving decision outputs...")
        json_path, yaml_path = orchestrator.save_decision(decision)
        
        # Print summary
        print_summary(decision)
        
        print(f" Analysis complete!")
        print(f"\n Outputs saved:")
        print(f"   - {json_path}")
        print(f"   - {yaml_path}")
        print(f"\n Detailed logs: logs/execution.log")
        print()
        
        return 0
        
    except Exception as e:
        logger.error(f"Error in main execution: {e}", exc_info=True)
        print(f"\n Error: {e}")
        print(f"Check logs/execution.log for details\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
