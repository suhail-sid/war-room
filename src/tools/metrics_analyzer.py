"""Metrics analysis tool for war room system."""
import statistics
from typing import Dict, List, Any


def analyze_metrics(metrics_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze metrics data to detect trends and anomalies.
    
    Args:
        metrics_data: List of metric dictionaries with daily values
        
    Returns:
        Dictionary with analysis findings
    """
    if not metrics_data:
        return {"error": "No metrics data provided"}
    
    findings = {
        "summary": {},
        "trends": {},
        "anomalies": [],
        "alerts": []
    }
    
    # Get all metric names (excluding 'date')
    metric_names = [k for k in metrics_data[0].keys() if k != 'date']
    
    for metric_name in metric_names:
        values = [m[metric_name] for m in metrics_data if metric_name in m]
        
        if not values:
            continue
            
        # Calculate summary stats
        findings["summary"][metric_name] = {
            "current": values[-1],
            "previous": values[0],
            "min": min(values),
            "max": max(values),
            "mean": statistics.mean(values),
            "change_pct": ((values[-1] - values[0]) / values[0] * 100) if values[0] != 0 else 0
        }
        
        # Detect trends
        trend = detect_trends(metrics_data, metric_name)
        if trend["direction"] != "stable":
            findings["trends"][metric_name] = trend
            
        # Check for anomalies
        if metric_name in ["crash_rate", "support_tickets", "api_latency_p95"]:
            if values[-1] > statistics.mean(values) * 1.5:
                findings["anomalies"].append({
                    "metric": metric_name,
                    "current_value": values[-1],
                    "expected_range": f"< {statistics.mean(values) * 1.5:.2f}",
                    "severity": "high" if values[-1] > statistics.mean(values) * 2 else "medium"
                })
        
        # Generate alerts based on thresholds
        if metric_name == "crash_rate" and values[-1] > 3.0:
            findings["alerts"].append({
                "metric": metric_name,
                "message": f"Crash rate critically high at {values[-1]}%",
                "severity": "critical"
            })
        elif metric_name == "d7_retention" and values[-1] < 50:
            findings["alerts"].append({
                "metric": metric_name,
                "message": f"D7 retention below target at {values[-1]}%",
                "severity": "high"
            })
        elif metric_name == "api_latency_p95" and values[-1] > 400:
            findings["alerts"].append({
                "metric": metric_name,
                "message": f"API latency exceeds acceptable threshold at {values[-1]}ms",
                "severity": "high"
            })
    
    return findings


def aggregate_metrics(metrics_data: List[Dict[str, Any]], metric_name: str) -> Dict[str, Any]:
    """
    Get summary statistics for a specific metric.
    
    Args:
        metrics_data: List of metric dictionaries
        metric_name: Name of the metric to aggregate
        
    Returns:
        Dictionary with aggregated statistics
    """
    values = [m[metric_name] for m in metrics_data if metric_name in m]
    
    if not values:
        return {"error": f"Metric '{metric_name}' not found in data"}
    
    return {
        "metric": metric_name,
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "stdev": statistics.stdev(values) if len(values) > 1 else 0,
        "latest": values[-1],
        "first": values[0],
        "total_change": values[-1] - values[0],
        "percent_change": ((values[-1] - values[0]) / values[0] * 100) if values[0] != 0 else 0
    }


def detect_trends(metrics_data: List[Dict[str, Any]], metric_name: str) -> Dict[str, Any]:
    """
    Detect trends in a specific metric using simple linear regression.
    
    Args:
        metrics_data: List of metric dictionaries
        metric_name: Name of the metric to analyze
        
    Returns:
        Dictionary with trend information
    """
    values = [m[metric_name] for m in metrics_data if metric_name in m]
    
    if len(values) < 2:
        return {"direction": "insufficient_data", "slope": 0, "confidence": "low"}
    
    # Simple linear regression
    n = len(values)
    x = list(range(n))
    y = values
    
    x_mean = statistics.mean(x)
    y_mean = statistics.mean(y)
    
    numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
    denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
    
    slope = numerator / denominator if denominator != 0 else 0
    
    # Determine direction and confidence
    threshold = abs(y_mean * 0.01)  # 1% of mean as threshold
    
    if abs(slope) < threshold:
        direction = "stable"
        confidence = "high"
    elif slope > 0:
        direction = "increasing"
        confidence = "high" if abs(slope) > threshold * 2 else "medium"
    else:
        direction = "decreasing"
        confidence = "high" if abs(slope) > threshold * 2 else "medium"
    
    return {
        "direction": direction,
        "slope": slope,
        "confidence": confidence,
        "change_per_day": slope,
        "total_change": values[-1] - values[0]
    }


def compare_periods(metrics_data: List[Dict[str, Any]], metric_name: str, days: int = 3) -> Dict[str, Any]:
    """
    Compare recent period vs baseline.
    
    Args:
        metrics_data: List of metric dictionaries
        metric_name: Name of the metric to compare
        days: Number of recent days to compare
        
    Returns:
        Dictionary with comparison results
    """
    values = [m[metric_name] for m in metrics_data if metric_name in m]
    
    if len(values) < days * 2:
        return {"error": "Insufficient data for comparison"}
    
    recent_values = values[-days:]
    baseline_values = values[:-days]
    
    recent_mean = statistics.mean(recent_values)
    baseline_mean = statistics.mean(baseline_values)
    
    change = recent_mean - baseline_mean
    percent_change = (change / baseline_mean * 100) if baseline_mean != 0 else 0
    
    return {
        "metric": metric_name,
        "recent_period_mean": recent_mean,
        "baseline_period_mean": baseline_mean,
        "absolute_change": change,
        "percent_change": percent_change,
        "is_improving": (
            percent_change > 0 if metric_name in ["activation_rate", "dau_wau_ratio", 
                                                    "d1_retention", "d7_retention", 
                                                    "payment_success_rate", "feature_adoption_rate"]
            else percent_change < 0
        )
    }
