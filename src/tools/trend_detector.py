"""Trend detection tool for metrics analysis."""
import statistics
from typing import List, Dict, Any


def detect_trends(metrics_data: List[Dict[str, Any]], metric_name: str) -> Dict[str, Any]:
    """
    Identify upward/downward trends in metrics.
    
    Args:
        metrics_data: List of metric dictionaries
        metric_name: Name of the metric to analyze
        
    Returns:
        Dictionary with trend information
    """
    values = [m[metric_name] for m in metrics_data if metric_name in m]
    
    if len(values) < 3:
        return {
            "metric": metric_name,
            "trend": "insufficient_data",
            "confidence": "none"
        }
    
    # Calculate moving averages
    window = min(3, len(values) // 2)
    moving_avg = []
    for i in range(len(values) - window + 1):
        window_avg = statistics.mean(values[i:i + window])
        moving_avg.append(window_avg)
    
    # Determine trend
    if len(moving_avg) < 2:
        trend_direction = "stable"
    else:
        start_avg = statistics.mean(moving_avg[:len(moving_avg)//2])
        end_avg = statistics.mean(moving_avg[len(moving_avg)//2:])
        
        change_pct = ((end_avg - start_avg) / start_avg * 100) if start_avg != 0 else 0
        
        if change_pct > 5:
            trend_direction = "increasing"
        elif change_pct < -5:
            trend_direction = "decreasing"
        else:
            trend_direction = "stable"
    
    # Calculate velocity (rate of change)
    if len(values) >= 2:
        recent_velocity = values[-1] - values[-2]
        avg_velocity = (values[-1] - values[0]) / (len(values) - 1)
    else:
        recent_velocity = 0
        avg_velocity = 0
    
    # Determine confidence based on consistency
    differences = [values[i+1] - values[i] for i in range(len(values)-1)]
    if differences:
        # Check if trend is consistent
        positive_changes = sum(1 for d in differences if d > 0)
        negative_changes = sum(1 for d in differences if d < 0)
        consistency = max(positive_changes, negative_changes) / len(differences)
        
        if consistency > 0.8:
            confidence = "high"
        elif consistency > 0.6:
            confidence = "medium"
        else:
            confidence = "low"
    else:
        confidence = "none"
    
    return {
        "metric": metric_name,
        "trend": trend_direction,
        "confidence": confidence,
        "current_value": values[-1],
        "starting_value": values[0],
        "total_change": values[-1] - values[0],
        "percent_change": ((values[-1] - values[0]) / values[0] * 100) if values[0] != 0 else 0,
        "recent_velocity": recent_velocity,
        "average_velocity": avg_velocity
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
        return {
            "error": "Insufficient data for period comparison",
            "required_days": days * 2,
            "available_days": len(values)
        }
    
    recent_values = values[-days:]
    baseline_values = values[:days]
    
    recent_mean = statistics.mean(recent_values)
    baseline_mean = statistics.mean(baseline_values)
    
    recent_stdev = statistics.stdev(recent_values) if len(recent_values) > 1 else 0
    baseline_stdev = statistics.stdev(baseline_values) if len(baseline_values) > 1 else 0
    
    change = recent_mean - baseline_mean
    percent_change = (change / baseline_mean * 100) if baseline_mean != 0 else 0
    
    # Determine if metric is "good" when increasing or decreasing
    positive_metrics = [
        "activation_rate", "dau_wau_ratio", "d1_retention", 
        "d7_retention", "payment_success_rate", "feature_adoption_rate"
    ]
    
    is_improving = (
        percent_change > 0 if metric_name in positive_metrics else percent_change < 0
    )
    
    # Determine significance
    if abs(percent_change) > 20:
        significance = "high"
    elif abs(percent_change) > 10:
        significance = "medium"
    else:
        significance = "low"
    
    return {
        "metric": metric_name,
        "comparison_period_days": days,
        "recent_period": {
            "mean": recent_mean,
            "stdev": recent_stdev,
            "min": min(recent_values),
            "max": max(recent_values)
        },
        "baseline_period": {
            "mean": baseline_mean,
            "stdev": baseline_stdev,
            "min": min(baseline_values),
            "max": max(baseline_values)
        },
        "change": {
            "absolute": change,
            "percent": percent_change,
            "is_improving": is_improving,
            "significance": significance
        },
        "interpretation": (
            f"{metric_name} has {'improved' if is_improving else 'degraded'} "
            f"by {abs(percent_change):.1f}% compared to baseline"
        )
    }
