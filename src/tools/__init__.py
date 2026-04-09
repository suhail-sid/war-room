"""Tools package for analysis."""
from .metrics_analyzer import analyze_metrics, aggregate_metrics, detect_trends, compare_periods
from .sentiment_analyzer import analyze_sentiment
from .trend_detector import detect_trends as detect_metric_trends, compare_periods as compare_metric_periods

__all__ = [
    'analyze_metrics', 'aggregate_metrics', 'detect_trends', 'compare_periods',
    'analyze_sentiment', 'detect_metric_trends', 'compare_metric_periods'
]
