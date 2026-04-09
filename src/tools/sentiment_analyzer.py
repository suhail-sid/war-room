"""Sentiment analysis tool for user feedback."""
from typing import List, Dict, Any
from collections import Counter


def analyze_sentiment(feedback_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze sentiment of feedback and extract key themes.
    
    Args:
        feedback_list: List of feedback dictionaries
        
    Returns:
        Dictionary with sentiment analysis results
    """
    if not feedback_list:
        return {"error": "No feedback data provided"}
    
    # Count sentiments
    sentiments = [f.get("sentiment", "neutral") for f in feedback_list]
    sentiment_counts = Counter(sentiments)
    
    # Extract themes from comments
    themes = extract_themes(feedback_list)
    
    # Calculate average rating
    ratings = [f.get("rating", 0) for f in feedback_list if "rating" in f]
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    
    # Analyze by rating groups
    positive_feedback = [f for f in feedback_list if f.get("rating", 0) >= 4]
    negative_feedback = [f for f in feedback_list if f.get("rating", 0) <= 2]
    neutral_feedback = [f for f in feedback_list if f.get("rating", 0) == 3]
    
    return {
        "total_feedback": len(feedback_list),
        "sentiment_breakdown": {
            "positive": sentiment_counts.get("positive", 0),
            "negative": sentiment_counts.get("negative", 0),
            "neutral": sentiment_counts.get("neutral", 0),
            "positive_pct": (sentiment_counts.get("positive", 0) / len(feedback_list) * 100),
            "negative_pct": (sentiment_counts.get("negative", 0) / len(feedback_list) * 100),
            "neutral_pct": (sentiment_counts.get("neutral", 0) / len(feedback_list) * 100)
        },
        "average_rating": avg_rating,
        "rating_distribution": {
            "5_star": sum(1 for f in feedback_list if f.get("rating") == 5),
            "4_star": sum(1 for f in feedback_list if f.get("rating") == 4),
            "3_star": sum(1 for f in feedback_list if f.get("rating") == 3),
            "2_star": sum(1 for f in feedback_list if f.get("rating") == 2),
            "1_star": sum(1 for f in feedback_list if f.get("rating") == 1)
        },
        "key_themes": themes,
        "positive_highlights": extract_highlights(positive_feedback),
        "negative_issues": extract_highlights(negative_feedback),
        "concern_level": determine_concern_level(sentiment_counts, len(feedback_list))
    }


def extract_themes(feedback_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Extract key themes from feedback comments."""
    # Define theme keywords
    theme_keywords = {
        "performance": ["slow", "loading", "lag", "performance", "speed", "fast"],
        "crashes": ["crash", "crashing", "freeze", "frozen", "bug", "broken"],
        "ui_ux": ["confusing", "ui", "ux", "interface", "navigation", "layout", "design"],
        "analytics_feature": ["analytics", "dashboard", "insights", "visualization", "reports"],
        "positive_general": ["love", "great", "amazing", "fantastic", "excellent", "best"]
    }
    
    theme_counts = {theme: 0 for theme in theme_keywords}
    theme_sentiments = {theme: {"positive": 0, "negative": 0, "neutral": 0} for theme in theme_keywords}
    
    for feedback in feedback_list:
        comment = feedback.get("comment", "").lower()
        sentiment = feedback.get("sentiment", "neutral")
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in comment for keyword in keywords):
                theme_counts[theme] += 1
                theme_sentiments[theme][sentiment] += 1
    
    # Build themes list
    themes = []
    for theme, count in sorted(theme_counts.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            dominant_sentiment = max(theme_sentiments[theme].items(), key=lambda x: x[1])[0]
            themes.append({
                "theme": theme,
                "mentions": count,
                "dominant_sentiment": dominant_sentiment,
                "sentiment_breakdown": theme_sentiments[theme]
            })
    
    return themes


def extract_highlights(feedback_list: List[Dict[str, Any]]) -> List[str]:
    """Extract key highlights from feedback."""
    comments = [f.get("comment", "") for f in feedback_list[:5]]  # Top 5
    return comments


def determine_concern_level(sentiment_counts: Counter, total: int) -> str:
    """Determine overall concern level based on sentiment distribution."""
    negative_pct = (sentiment_counts.get("negative", 0) / total * 100) if total > 0 else 0
    positive_pct = (sentiment_counts.get("positive", 0) / total * 100) if total > 0 else 0
    
    if negative_pct > 50:
        return "critical"
    elif negative_pct > 35:
        return "high"
    elif negative_pct > 20:
        return "medium"
    elif positive_pct > 60:
        return "low"
    else:
        return "medium"
