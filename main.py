#!/usr/bin/env python3
# =============================================================================
# main.py — AI Prompt Generator
# =============================================================================
# Entry point for the CLI application.
#
# Flow:
#   1. Select a topic category
#   2. Select (or type) a subtopic
#   3. Select a prompt style
#   4. Optionally refine with focus, audience, length, extra instructions
#   5. Generate and display the structured prompt
#   6. Save to .txt or .json (optional)
#   7. Loop: generate another or exit
#
# Usage:
#   python main.py
#   python main.py --history        (view saved prompts)
#   python main.py --quick          (skip optional refinement steps)
# =============================================================================

import argparse
import os
import sys

# ── Ensure local packages resolve regardless of working directory ──────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generator.prompt_builder import PromptBuilder, PromptConfig
from generator.saver import save_prompt, list_saved_prompts
from utils.display import (
    Color, c,
    print_banner, print_section, print_success, print_warning,
    print_error, print_info, print_label,
    print_menu_item, prompt_input, prompt_choice,
    print_prompt_box, print_plain_prompt,
)
from utils.validator import validate_topic_name, validate_audience

# ---------------------------------------------------------------------------
# Initialise the builder once (loads JSON configs)
# ---------------------------------------------------------------------------
builder = PromptBuilder()


# ============================================================================
# STEP FUNCTIONS
# Each function handles one step of the interactive wizard.
# ============================================================================

def step_select_topic() -> str:
    """
    Step 1: Presents the topic category menu and returns the chosen key.
    """
    print_section("Step 1 of 5 — Choose a Topic Category", "①")
    topics = builder.topic_list()

    for i, (key, data) in enumerate(topics.items(), start=1):
        print_menu_item(i, data["icon"], data["label"], data["description"])
        print()

    choice = prompt_choice(
        f"Enter a number (1–{len(topics)})",
        range(1, len(topics) + 1),
    )
    return list(topics.keys())[choice - 1]


def step_select_subtopic(topic_key: str) -> str:
    """
    Step 2: Presents subtopics for the chosen category.
    The user can pick a preset or type their own.
    """
    print_section("Step 2 of 5 — Choose a Subtopic", "②")

    subtopics = builder.get_subtopics(topic_key)
    topic_label = builder.topic_list()[topic_key]["label"]

    print(c(f"  Preset subtopics for {topic_label}:\n", Color.BRIGHT_WHITE))
    for i, sub in enumerate(subtopics, start=1):
        print(f"  {c(f'[{i}]', Color.BRIGHT_YELLOW)}  {sub}")

    print(f"\n  {c('[0]', Color.BRIGHT_YELLOW)}  ✏️   Type my own subtopic\n")

    choice = prompt_choice(
        f"Enter a number (0–{len(subtopics)})",
        range(0, len(subtopics) + 1),
    )

    if choice == 0:
        while True:
            custom = prompt_input("Type your subtopic")
            valid, err = validate_topic_name(custom)
            if valid:
                return custom
            print_warning(err)
    else:
        return subtopics[choice - 1]


def step_select_style() -> str:
    """
    Step 3: Presents the style menu and returns the chosen key.
    """
    print_section("Step 3 of 5 — Choose a Prompt Style", "③")
    styles = builder.style_list()

    for i, (key, data) in enumerate(styles.items(), start=1):
        print_menu_item(i, data["icon"], data["label"], data["description"])
        print()

    choice = prompt_choice(
        f"Enter a number (1–{len(styles)})",
        range(1, len(styles) + 1),
    )
    return list(styles.keys())[choice - 1]


def step_refinement(topic_key: str, style_key: str, quick: bool = False) -> dict:
    """
    Step 4: Collects optional refinements — focus angle, audience, length, extras.
    In --quick mode, skips this step entirely.

    Returns:
        A dict with keys: custom_focus, audience, word_count, extra_instructions.
    """
    defaults = {
        "custom_focus": "",
        "audience": "",
        "word_count": None,
        "extra_instructions": "",
    }

    if quick:
        return defaults

    print_section("Step 4 of 5 — Refine Your Prompt  (all optional)", "④")
    print(c("  Press Enter to skip any field.\n", Color.DIM))

    # --- Focus angle ---
    print_label("Focus angle", "narrow the topic to a specific angle or question")
    focus = prompt_input("e.g. 'practical applications for beginners' or skip")
    defaults["custom_focus"] = focus

    # --- Target audience ---
    audience_default = builder.topic_list()[topic_key]["audience_default"]
    print_label("Target audience", f"default: {audience_default}")
    audience_raw = prompt_input("e.g. 'senior executives', 'high school students', or skip")
    if audience_raw:
        valid, err = validate_audience(audience_raw)
        if valid:
            defaults["audience"] = audience_raw
        else:
            print_warning(f"{err} Using default audience.")

    # --- Word count ---
    print_label("Approximate word count", "e.g. 300, 500, 1000 — or skip")
    wc_raw = prompt_input("Word count (or skip)")
    if wc_raw:
        try:
            wc = int(wc_raw)
            if 50 <= wc <= 10000:
                defaults["word_count"] = wc
            else:
                print_warning("Word count should be between 50 and 10,000. Skipping.")
        except ValueError:
            print_warning("Not a valid number. Skipping word count.")

    # --- Extra instructions ---
    print_label("Extra instructions", "anything else the AI should know or do")
    extra = prompt_input("e.g. 'Include a real case study' or skip")
    defaults["extra_instructions"] = extra

    return defaults


def step_generate_and_display(config: PromptConfig) -> object:
    """
    Step 5: Builds the prompt and renders the output.

    Returns:
        The PromptResult object.
    """
    print_section("Step 5 of 5 — Your Generated Prompt", "⑤")

    result = builder.build(config)

    # Metadata shown in the box header
    metadata = {
        "topic":    f"{result.topic_label} › {result.subtopic}",
        "style":    result.style_label,
        "audience": result.audience,
        "quality":  f"{result.quality_score}/100 {'★' * (result.quality_score // 20)}",
    }
    if result.word_count_hint:
        metadata["length"] = f"~{result.word_count_hint} words"

    print_prompt_box(result.prompt_text, metadata)
    print_plain_prompt(result.prompt_text)

    # Show the usage tip
    if result.tip:
        print(c(f"  {result.tip}", Color.BRIGHT_YELLOW))
        print()

    return result


def step_save(result) -> None:
    """
    Offers to save the generated prompt to a file.
    """
    print_section("Save Your Prompt", "💾")
    print(c("  Would you like to save this prompt?\n", Color.BRIGHT_WHITE))
    print(f"  {c('[1]', Color.BRIGHT_YELLOW)}  📄  Save as .txt  (human-readable)")
    print(f"  {c('[2]', Color.BRIGHT_YELLOW)}  📦  Save as .json (structured data)")
    print(f"  {c('[0]', Color.BRIGHT_YELLOW)}  ✗   Skip — don't save\n")

    choice = prompt_choice("Enter a number (0–2)", range(0, 3))

    if choice == 0:
        print_info("Skipped saving.")
        return

    fmt  = "txt" if choice == 1 else "json"
    path = save_prompt(result, format=fmt)
    print_success(f"Saved to: {path}")


# ============================================================================
# HISTORY VIEW
# ============================================================================

def show_history() -> None:
    """
    Displays the list of previously saved prompts.
    Called when the user runs `python main.py --history`.
    """
    print_banner()
    print_section("Saved Prompt History", "📂")

    prompts = list_saved_prompts()
    if not prompts:
        print_info("No saved prompts found in outputs/")
        print_info("Generate and save a prompt first.\n")
        return

    for i, p in enumerate(prompts, start=1):
        print(f"  {c(str(i).rjust(3), Color.BRIGHT_YELLOW)}.  {p['filename']}")
        print(c(f"         Modified: {p['modified']}", Color.DIM))
        print()

    print_info(f"Total saved prompts: {len(prompts)}\n")


# ============================================================================
# MAIN WIZARD LOOP
# ============================================================================

def run_wizard(quick: bool = False) -> None:
    """
    Runs the full interactive prompt generation wizard.
    Loops until the user chooses to exit.
    """
    print_banner()
    print(c("  Welcome! This tool builds perfectly structured prompts for any AI model.", Color.CYAN))
    print(c("  Follow the steps below — it takes less than a minute.\n", Color.DIM))

    while True:
        try:
            # ── Step 1: Topic ───────────────────────────────────────────
            topic_key = step_select_topic()

            # ── Step 2: Subtopic ────────────────────────────────────────
            subtopic = step_select_subtopic(topic_key)

            # ── Step 3: Style ───────────────────────────────────────────
            style_key = step_select_style()

            # ── Step 4: Refinement ──────────────────────────────────────
            refinement = step_refinement(topic_key, style_key, quick=quick)

            # ── Step 5: Build & Display ─────────────────────────────────
            config = PromptConfig(
                topic_key=topic_key,
                style_key=style_key,
                subtopic=subtopic,
                custom_focus=refinement["custom_focus"],
                audience=refinement["audience"],
                word_count=refinement["word_count"],
                extra_instructions=refinement["extra_instructions"],
            )
            result = step_generate_and_display(config)

            # ── Save ────────────────────────────────────────────────────
            step_save(result)

        except KeyboardInterrupt:
            print(c("\n\n  Interrupted. Returning to start…\n", Color.YELLOW))
            continue

        # ── Loop or exit ────────────────────────────────────────────────
        print_section("What Next?", "🔄")
        print(f"  {c('[1]', Color.BRIGHT_YELLOW)}  ✨  Generate another prompt")
        print(f"  {c('[0]', Color.BRIGHT_YELLOW)}  👋  Exit\n")

        again = prompt_choice("Enter a number (0 or 1)", range(0, 2))
        if again == 0:
            print(c("\n  Thanks for using AI Prompt Generator! Happy prompting. 🚀\n", Color.BRIGHT_CYAN))
            sys.exit(0)
        else:
            print()


# ============================================================================
# CLI ARGUMENT PARSING
# ============================================================================

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ai_prompt_generator",
        description="🤖 AI Prompt Generator — build structured prompts for any AI model.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python main.py                  Interactive wizard (full mode)
              python main.py --quick          Wizard without optional refinements
              python main.py --history        View previously saved prompts
        """),
    )
    parser.add_argument(
        "--quick", "-q",
        action="store_true",
        help="Skip optional refinement step (faster generation)",
    )
    parser.add_argument(
        "--history", "-H",
        action="store_true",
        help="Show the list of previously saved prompts and exit",
    )
    return parser.parse_args()


import textwrap

if __name__ == "__main__":
    args = parse_args()

    if args.history:
        show_history()
        sys.exit(0)

    run_wizard(quick=args.quick)
