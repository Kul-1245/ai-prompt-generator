# =============================================================================
# generator/prompt_builder.py
# Core engine that assembles a structured AI prompt from topic + style configs.
#
# ARCHITECTURE:
#   PromptBuilder.build() takes a PromptConfig and returns a PromptResult.
#   All template logic lives here; the config files stay data-only.
# =============================================================================

import json
import os
import textwrap
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data classes — clean containers for input and output
# ---------------------------------------------------------------------------

@dataclass
class PromptConfig:
    """Holds every parameter the user selected or entered."""
    topic_key:    str           # Key into topics.json  (e.g. 'technology')
    style_key:    str           # Key into styles.json  (e.g. 'educational')
    subtopic:     str           # Chosen or typed subtopic (e.g. 'Machine Learning')
    custom_focus: str = ""      # Optional freeform focus angle
    audience:     str = ""      # Who the prompt output is written for
    word_count:   Optional[int] = None   # Requested length hint
    extra_instructions: str = ""         # Any extra instructions to append


@dataclass
class PromptResult:
    """Holds the fully assembled prompt and useful metadata."""
    prompt_text:    str
    topic_label:    str
    style_label:    str
    subtopic:       str
    audience:       str
    word_count_hint: Optional[int]
    created_at:     str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    quality_score:  int = 0     # A rough richness score (0–100)
    tip:            str = ""    # A usage tip for this style

    def to_dict(self) -> dict:
        """Converts the result to a plain dict for JSON serialisation."""
        return {
            "created_at":      self.created_at,
            "topic":           self.topic_label,
            "style":           self.style_label,
            "subtopic":        self.subtopic,
            "audience":        self.audience,
            "word_count_hint": self.word_count_hint,
            "quality_score":   self.quality_score,
            "prompt":          self.prompt_text,
            "tip":             self.tip,
        }


# ---------------------------------------------------------------------------
# Tips library — per-style usage tips shown after generation
# ---------------------------------------------------------------------------

STYLE_TIPS: dict[str, str] = {
    "educational": (
        "💡 Tip: Paste this into ChatGPT or Claude and append 'Include a quiz "
        "at the end' for an interactive learning session."
    ),
    "storytelling": (
        "💡 Tip: Add 'Write in the style of [author]' at the end to tailor the "
        "narrative voice to a specific tone."
    ),
    "professional": (
        "💡 Tip: Prepend the prompt with real data or context from your industry "
        "for sharper, more relevant analysis."
    ),
    "creative": (
        "💡 Tip: Rerun this prompt multiple times — creative prompts thrive on "
        "iteration. Compare 3 outputs and cherry-pick the best ideas."
    ),
    "technical": (
        "💡 Tip: Specify your tech stack in the focus field (e.g. 'using Python "
        "3.12 and FastAPI') for implementation-ready output."
    ),
}


# ---------------------------------------------------------------------------
# PromptBuilder
# ---------------------------------------------------------------------------

class PromptBuilder:
    """
    Assembles a structured AI prompt from a PromptConfig.

    The builder loads the topic and style templates, interpolates variables,
    and assembles the sections into a single coherent prompt string.
    """

    CONFIG_DIR = Path(__file__).parent.parent / "config"

    def __init__(self) -> None:
        self._topics: dict = self._load_json("topics.json")
        self._styles: dict = self._load_json("styles.json")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(self, config: PromptConfig) -> PromptResult:
        """
        Builds and returns a PromptResult from the given PromptConfig.

        Raises:
            KeyError: If topic_key or style_key are not found in config files.
        """
        topic = self._topics[config.topic_key]
        style = self._styles[config.style_key]

        # Resolve the audience — use user input or fall back to the topic default
        audience = config.audience.strip() or topic["audience_default"]

        # Build each section of the prompt
        sections = [
            self._build_role_section(style, audience),
            self._build_task_section(config, topic, style),
            self._build_context_section(config, topic),
            self._build_format_section(style, config),
            self._build_constraints_section(style, config),
        ]

        # Join sections with blank lines; filter out any empty ones
        prompt_text = "\n\n".join(s for s in sections if s.strip())

        # Compute a quality score based on how many fields the user filled in
        quality_score = self._compute_quality_score(config)

        return PromptResult(
            prompt_text=prompt_text,
            topic_label=topic["label"],
            style_label=style["label"],
            subtopic=config.subtopic,
            audience=audience,
            word_count_hint=config.word_count,
            quality_score=quality_score,
            tip=STYLE_TIPS.get(config.style_key, ""),
        )

    def topic_list(self) -> dict:
        """Returns the full topics dict (key → data)."""
        return self._topics

    def style_list(self) -> dict:
        """Returns the full styles dict (key → data)."""
        return self._styles

    def get_subtopics(self, topic_key: str) -> list[str]:
        """Returns the subtopics list for a given topic key."""
        return self._topics.get(topic_key, {}).get("subtopics", [])

    # ------------------------------------------------------------------
    # Section builders
    # ------------------------------------------------------------------

    def _build_role_section(self, style: dict, audience: str) -> str:
        """
        Section 1: Assigns a persona and sets the high-level goal.
        e.g. "Act as an expert educator. Your goal is to teach developers."
        """
        template = style["modifiers"]["opening"]
        return template.format(
            persona=style["persona"],
            audience=audience,
        )

    def _build_task_section(
        self, config: PromptConfig, topic: dict, style: dict
    ) -> str:
        """
        Section 2: The core task instruction.
        e.g. "Explain Machine Learning in the context of Data Science."
        """
        verb = style["instruction_verbs"][0].capitalize()

        # Build a rich task description
        task_parts = [
            f"{verb} **{config.subtopic}**",
        ]

        if config.custom_focus:
            task_parts.append(f"with a specific focus on: {config.custom_focus}")

        task_parts.append(
            f"in the broader context of {topic['label']}."
        )

        task = " ".join(task_parts)

        # Add depth instruction from the style template
        depth = style["modifiers"]["depth_instruction"]
        return f"{task}\n\n{depth}"

    def _build_context_section(
        self, config: PromptConfig, topic: dict
    ) -> str:
        """
        Section 3: Provides keywords, domain context, and any extra instructions.
        """
        keywords = ", ".join(topic["keywords"])
        lines = [
            f"Relevant domain keywords to weave naturally into your response: {keywords}.",
        ]

        if config.extra_instructions:
            lines.append(f"Additional requirements: {config.extra_instructions}")

        return " ".join(lines)

    def _build_format_section(
        self, style: dict, config: PromptConfig
    ) -> str:
        """
        Section 4: Output format instructions.
        """
        format_instr = style["modifiers"]["format_instruction"]
        output_format = style["output_format"]

        lines = [
            f"FORMAT YOUR RESPONSE AS: {output_format}.",
            "",
            format_instr,
        ]

        if config.word_count:
            lines.append(
                f"\nTarget length: approximately {config.word_count} words. "
                "Prioritise depth and quality over hitting an exact count."
            )

        return "\n".join(lines)

    def _build_constraints_section(
        self, style: dict, config: PromptConfig
    ) -> str:
        """
        Section 5: Tone, quality constraints, and closing instruction.
        """
        closing = style["modifiers"]["closing"]
        return closing.format(tone=style["tone"])

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _load_json(self, filename: str) -> dict:
        """Loads and parses a JSON config file from the config directory."""
        path = self.CONFIG_DIR / filename
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _compute_quality_score(self, config: PromptConfig) -> int:
        """
        Computes a 0–100 richness score based on how much context the user provided.
        More context → higher score → richer, more specific prompt.
        """
        score = 40  # Base score for choosing a topic + style
        if config.subtopic:       score += 20
        if config.custom_focus:   score += 20
        if config.audience:       score += 10
        if config.word_count:     score +=  5
        if config.extra_instructions: score += 5
        return min(score, 100)
