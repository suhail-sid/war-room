# War Room System Configuration
# Change these settings to control system behavior

# ============================================================================
# LLM MODE CONTROL
# ============================================================================

# Set to True to use GPT-4 for decision synthesis
# Set to False to use rule-based algorithms
USE_LLM = False

# Note: Even if USE_LLM=True, you still need:
# - OPENAI_API_KEY in .env file
# - openai package installed (pip install openai)
# If these are missing, system falls back to algorithms automatically

# ============================================================================
# OTHER SETTINGS
# ============================================================================

# Minimum confidence threshold for decisions
CONFIDENCE_THRESHOLD = 0.7

# Enable detailed logging
VERBOSE_LOGGING = True

# ============================================================================
# HOW TO SWITCH MODES
# ============================================================================

# ALGORITHM MODE (Fast, Free, Reliable):
#   USE_LLM = False
#   
#   Pros: Instant results, no API costs, deterministic
#   Best for: Demos, testing, production without LLM dependency

# LLM MODE (AI-Enhanced, Costs $0.03/run):
#   USE_LLM = False
#   
#   Pros: More nuanced reasoning, natural language explanations
#   Requires: Valid OPENAI_API_KEY in .env file
#   Best for: Showing AI capabilities, complex edge cases

# ============================================================================
