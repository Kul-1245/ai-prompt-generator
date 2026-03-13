# 🤖 AI Prompt Generator

> A Python CLI tool that builds expertly structured prompts for AI models like ChatGPT, Claude, Gemini, and more — in under a minute.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![No Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
  - [Full Interactive Mode](#full-interactive-mode)
  - [Quick Mode](#quick-mode)
  - [View History](#view-history)
  - [Programmatic API](#programmatic-api)
- [Prompt Styles](#-prompt-styles)
- [Topic Categories](#-topic-categories)
- [Example Terminal Session](#-example-terminal-session)
- [Example Output](#-example-output)
- [Configuration](#-configuration)
- [Running Tests](#-running-tests)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🌟 Overview

**AI Prompt Generator** solves a common problem: writing effective AI prompts is a skill, and most people don't know how to do it well.

This CLI tool guides you through a 5-step wizard to build a structured, optimised prompt by combining:

- A **topic category** (Technology, Science, Business, etc.)
- A specific **subtopic** (Machine Learning, Climate Science, Product Strategy…)
- A **prompt style** (Educational, Storytelling, Professional, Creative, Technical)
- Optional **refinements** (focus angle, target audience, word count)

The result is a ready-to-paste, professionally structured prompt that consistently outperforms ad-hoc prompting.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎯 **5-Step Wizard** | Guided CLI experience — no prompt engineering experience needed |
| 📚 **8 Topic Categories** | Technology, Science, Business, Creative, Education, Health, Philosophy, History |
| 🎨 **5 Prompt Styles** | Educational, Storytelling, Professional, Creative & Exploratory, Technical |
| 🔍 **Smart Refinement** | Add a focus angle, audience, word count, and custom instructions |
| 📊 **Quality Score** | 0–100 score shows how rich and specific your prompt is |
| 💾 **Save Prompts** | Export to `.txt` (readable) or `.json` (structured) |
| 📂 **History View** | List all previously saved prompts with timestamps |
| ⚡ **Quick Mode** | Skip refinements for instant generation |
| 🎨 **Coloured Output** | Beautiful ANSI-styled terminal UI |
| 📦 **Zero Dependencies** | Runs on Python standard library only |

---

## 📁 Project Structure

```
ai_prompt_generator/
│
├── main.py                      # CLI entry point — wizard loop
├── requirements.txt             # No required deps; pytest for tests
├── README.md
│
├── generator/
│   ├── __init__.py
│   ├── prompt_builder.py        # Core engine: assembles prompts from config
│   └── saver.py                 # Saves prompts to .txt or .json
│
├── config/
│   ├── topics.json              # Topic categories, subtopics, keywords
│   └── styles.json              # Style personas, tones, format templates
│
├── utils/
│   ├── __init__.py
│   ├── display.py               # ANSI colours, banner, menus, prompt box
│   └── validator.py             # Input validation and filename sanitisation
│
└── outputs/                     # Auto-created — stores saved prompts
    ├── prompt_technology_educational_20241201_143022.txt
    └── prompt_business_professional_20241201_143510.json
```

---

## ⚙️ Installation

### Requirements

- **Python 3.10 or higher** ([download here](https://www.python.org/downloads/))
- No external packages required

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/yourname/ai-prompt-generator.git
cd ai-prompt-generator

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows

# 3. No installation needed — run directly!
python main.py
```

---

## 🚀 Usage

### Full Interactive Mode

```bash
python main.py
```

Launches the 5-step wizard:

1. **Choose a topic category** from 8 options
2. **Choose a subtopic** (presets or type your own)
3. **Choose a prompt style** from 5 options
4. **Refine** (optional): focus angle, audience, word count, extra instructions
5. **Get your prompt** — displayed in a styled box with a plain-text copy

### Quick Mode

```bash
python main.py --quick
# or
python main.py -q
```

Skips the optional refinement step (Step 4) — generates a solid prompt in ~20 seconds.

### View History

```bash
python main.py --history
# or
python main.py -H
```

Lists all prompts you've saved to the `outputs/` folder.

### Programmatic API

Use the builder directly in your own scripts:

```python
from generator.prompt_builder import PromptBuilder, PromptConfig
from generator.saver import save_prompt

builder = PromptBuilder()

config = PromptConfig(
    topic_key    = "technology",
    style_key    = "educational",
    subtopic     = "Machine Learning",
    custom_focus = "practical applications for beginners",
    audience     = "software developers new to AI",
    word_count   = 500,
    extra_instructions = "Include a Python code example",
)

result = builder.build(config)

print(result.prompt_text)      # The full assembled prompt
print(result.quality_score)    # e.g. 100
print(result.tip)              # Usage tip for this style

# Save to file
path = save_prompt(result, format="txt")   # or "json"
print(f"Saved to: {path}")
```

**Available topic keys:** `technology`, `science`, `business`, `creative`, `education`, `health`, `philosophy`, `history`

**Available style keys:** `educational`, `storytelling`, `professional`, `creative`, `technical`

---

## 🎨 Prompt Styles

| Style | Icon | Best For |
|---|---|---|
| **Educational** | 🎓 | Explanations, tutorials, learning content |
| **Storytelling** | 📖 | Narratives, case studies, engaging content |
| **Professional** | 💼 | Reports, analysis, executive summaries |
| **Creative & Exploratory** | ✨ | Brainstorming, ideation, unconventional angles |
| **Technical & Precise** | ⚙️ | Documentation, specs, implementation guides |

---

## 🗂️ Topic Categories

| Topic | Icon | Subtopics Include |
|---|---|---|
| Technology | 💻 | AI, Web Dev, Cybersecurity, Cloud, Data Science… |
| Science | 🔬 | Physics, Biology, Astronomy, Neuroscience… |
| Business | 📊 | Entrepreneurship, Marketing, Finance, Leadership… |
| Creative Arts | 🎨 | Writing, Design, Music, Screenwriting, Poetry… |
| Education | 📚 | Curriculum, Online Learning, EdTech, STEM… |
| Health & Wellness | 🏥 | Mental Health, Nutrition, Fitness, Research… |
| Philosophy | 🧠 | Ethics, Logic, Existentialism, Political Phil… |
| History | 🏛️ | Ancient Civilizations, World Wars, Social Movements… |

---

## 🖥️ Example Terminal Session

```
  ╔═══════════════════════════════════════════════════════╗
  ║                                                       ║
  ║    🤖  AI  P R O M P T  G E N E R A T O R  🤖        ║
  ║                                                       ║
  ╚═══════════════════════════════════════════════════════╝

  Welcome! This tool builds perfectly structured prompts for any AI model.

  ───────────────────────────────────────────────────────
  ①  STEP 1 OF 5 — CHOOSE A TOPIC CATEGORY
  ───────────────────────────────────────────────────────

  [1]  💻  Technology
           Software, AI, hardware, cybersecurity, and innovation

  [2]  🔬  Science
           Physics, biology, chemistry, space, and research
  ...

  ❯ 1

  ───────────────────────────────────────────────────────
  ②  STEP 2 OF 5 — CHOOSE A SUBTOPIC
  ───────────────────────────────────────────────────────

  Preset subtopics for Technology:

  [1]  Artificial Intelligence
  [2]  Web Development
  [3]  Cybersecurity
  ...
  [0]  ✏️   Type my own subtopic

  ❯ 1

  ───────────────────────────────────────────────────────
  ③  STEP 3 OF 5 — CHOOSE A PROMPT STYLE
  ───────────────────────────────────────────────────────

  [1]  🎓  Educational
           Clear, structured, beginner-to-advanced explanations
  ...

  ❯ 1
```

---

## 📄 Example Output

```
╔═════════════════════════════════════════════════════════════╗
║  🤖  GENERATED PROMPT                                       ║
╠═════════════════════════════════════════════════════════════╣
║  Topic     : Technology › Artificial Intelligence           ║
║  Style     : Educational                                    ║
║  Audience  : software developers new to AI                  ║
║  Quality   : 100/100 ★★★★★                                  ║
╠═════════════════════════════════════════════════════════════╣
║                                                             ║
║  Act as an expert educator and subject-matter specialist.   ║
║  Your goal is to make complex ideas accessible to           ║
║  software developers new to AI.                             ║
║                                                             ║
║  Explain **Artificial Intelligence** with a specific focus  ║
║  on: practical applications for beginners in the broader    ║
║  context of Technology.                                     ║
║                                                             ║
║  Start with foundational concepts, then progressively       ║
║  build to advanced ideas. Use concrete real-world examples  ║
║  and analogies to reinforce understanding.                  ║
║                                                             ║
║  FORMAT YOUR RESPONSE AS: structured explanation with       ║
║  examples, analogies, and key takeaways.                    ║
║                                                             ║
╚═════════════════════════════════════════════════════════════╝

  💡 Tip: Paste this into ChatGPT or Claude and append
     'Include a quiz at the end' for an interactive learning session.
```

**Saved output (`.json`):**

```json
{
  "created_at": "2024-12-01 14:30:22",
  "topic": "Technology",
  "style": "Educational",
  "subtopic": "Artificial Intelligence",
  "audience": "software developers new to AI",
  "word_count_hint": 500,
  "quality_score": 100,
  "prompt": "Act as an expert educator...",
  "tip": "💡 Tip: Paste this into ChatGPT..."
}
```

---

## 🔧 Configuration

All content lives in two JSON files — easy to extend without touching Python code:

### `config/topics.json`

```json
{
  "technology": {
    "label": "Technology",
    "icon": "💻",
    "description": "Software, AI, hardware...",
    "keywords": ["system", "architecture", "implementation"],
    "audience_default": "developers and tech enthusiasts",
    "subtopics": ["Artificial Intelligence", "Web Development", ...]
  }
}
```

### `config/styles.json`

```json
{
  "educational": {
    "label": "Educational",
    "persona": "an expert educator and subject-matter specialist",
    "tone": "clear, informative, and accessible",
    "output_format": "structured explanation with examples...",
    "instruction_verbs": ["explain", "break down", "illustrate"],
    "modifiers": {
      "opening": "Act as {persona}. Your goal is...",
      "depth_instruction": "Start with foundational concepts...",
      "format_instruction": "Structure your response with...",
      "closing": "Ensure your language is {tone}..."
    }
  }
}
```

**To add a new topic:** Add an entry to `topics.json` following the same structure.

**To add a new style:** Add an entry to `styles.json` with all required modifier keys.

---

## 🧪 Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## 🤝 Contributing

Contributions are welcome! Ideas for extension:

- Add more topic categories (Law, Finance, Sports…)
- Add a `--batch` mode to generate multiple prompts from a CSV
- Add clipboard copy support (`pyperclip`)
- Build a REST API wrapper around the builder
- Add prompt history search

To contribute:
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-topic`
3. Commit your changes: `git commit -m 'Add: law topic category'`
4. Push and open a Pull Request

---

## 📄 License

MIT License — free to use, modify, and distribute. See [LICENSE](LICENSE) for details.

---

<p align="center">Built with ❤️ and Python • Zero dependencies • Works everywhere</p>
