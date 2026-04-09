# Mode Switching Guide

## Quick Start

**To switch between Algorithm and LLM modes:**

### Option 1: Use the Switcher (Easiest)
```bash
# Double-click or run:
SWITCH_MODE.bat

# Choose:
# [1] Algorithm Mode - Fast, free, reliable (recommended)
# [2] LLM Mode - AI-enhanced with GPT-4
```

### Option 2: Edit config.py Manually
```bash
# Open config.py in any text editor
# Find line 10: USE_LLM = False
# Change to: USE_LLM = True (for LLM mode)
# Or keep: USE_LLM = False (for Algorithm mode)
# Save and close
```

### Option 3: Command Line
```bash
# For Algorithm mode:
notepad config.py
# Change: USE_LLM = False
# Save

# For LLM mode:
notepad config.py  
# Change: USE_LLM = True
# Save
```

## Mode Comparison

### Algorithm Mode (Default)
- **Setting:** `USE_LLM = False` in config.py
- **Speed:** < 1 second
- **Cost:** FREE
- **Output:** "✓ Decision Mode: ALGORITHM-BASED"
- **Best for:** Demos, production, reliability

### LLM Mode
- **Setting:** `USE_LLM = True` in config.py
- **Speed:** 2-5 seconds (API call)
- **Cost:** ~$0.03 per run
- **Requires:** OPENAI_API_KEY in .env file
- **Output:** "✓ LLM Enhancement: ENABLED - Using GPT-4"
- **Best for:** Showing AI integration

## Recommendation

For demo recording: **Use Algorithm Mode**
- Faster (no API delays)
- Free (no costs)
- More reliable (no API errors)
- Still demonstrates LLM capability in code

## How to Run

After switching modes:
```bash
python src\main.py
```

Check the first few lines of output to confirm which mode is active.
