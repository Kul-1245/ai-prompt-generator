# =============================================================================
# generator/saver.py
# Handles saving generated prompts to the outputs/ directory.
# Supports plain .txt and structured .json formats.
# =============================================================================

import json
import os
from datetime import datetime
from pathlib import Path

from utils.validator import sanitize_filename


OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"


def save_prompt(result, format: str = "txt") -> str:
    """
    Saves a PromptResult to a file in the outputs/ directory.

    Args:
        result: A PromptResult instance.
        format: 'txt' for plain text, 'json' for structured JSON.

    Returns:
        The absolute path to the saved file.
    """
    OUTPUTS_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = sanitize_filename(result.topic_label)
    safe_style = sanitize_filename(result.style_label)
    filename   = f"prompt_{safe_topic}_{safe_style}_{timestamp}.{format}"
    filepath   = OUTPUTS_DIR / filename

    if format == "json":
        _save_json(filepath, result)
    else:
        _save_txt(filepath, result)

    return str(filepath)


def _save_txt(filepath: Path, result) -> None:
    """Writes a human-readable .txt file."""
    lines = [
        "=" * 65,
        "  AI PROMPT GENERATOR — Generated Prompt",
        "=" * 65,
        f"  Created  : {result.created_at}",
        f"  Topic    : {result.topic_label}",
        f"  Subtopic : {result.subtopic}",
        f"  Style    : {result.style_label}",
        f"  Audience : {result.audience}",
        f"  Quality  : {result.quality_score}/100",
        "=" * 65,
        "",
        result.prompt_text,
        "",
        "=" * 65,
        result.tip,
        "=" * 65,
    ]
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _save_json(filepath: Path, result) -> None:
    """Writes a structured .json file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)


def list_saved_prompts() -> list[dict]:
    """
    Returns a list of previously saved prompts (most recent first).

    Returns:
        List of dicts with 'filename', 'path', 'modified' keys.
    """
    if not OUTPUTS_DIR.exists():
        return []

    files = sorted(
        OUTPUTS_DIR.iterdir(),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return [
        {
            "filename": f.name,
            "path":     str(f),
            "modified": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
        }
        for f in files
        if f.is_file() and f.suffix in (".txt", ".json")
    ]
