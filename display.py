# =============================================================================
# utils/display.py
# Terminal display helpers — colours, banners, tables, and styled output.
# Uses ANSI escape codes (no third-party libraries required).
# =============================================================================

import os
import sys
import textwrap


# ---------------------------------------------------------------------------
# ANSI colour / style codes
# Each code resets back to default at the end of the string with RESET.
# ---------------------------------------------------------------------------
class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    UNDERLINE = "\033[4m"

    # Foreground colours
    BLACK   = "\033[30m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"

    # Bright foreground colours
    BRIGHT_RED     = "\033[91m"
    BRIGHT_GREEN   = "\033[92m"
    BRIGHT_YELLOW  = "\033[93m"
    BRIGHT_BLUE    = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN    = "\033[96m"
    BRIGHT_WHITE   = "\033[97m"

    # Background colours
    BG_BLUE    = "\033[44m"
    BG_CYAN    = "\033[46m"
    BG_GREEN   = "\033[42m"
    BG_YELLOW  = "\033[43m"
    BG_MAGENTA = "\033[45m"


def _supports_color() -> bool:
    """Returns True if the terminal supports ANSI colour codes."""
    # Disable colours when output is piped to a file
    if not sys.stdout.isatty():
        return False
    # Windows: only enable if running in Windows Terminal or VS Code
    if sys.platform == "win32":
        return os.environ.get("WT_SESSION") is not None or "TERM_PROGRAM" in os.environ
    return True


USE_COLOR = _supports_color()


def c(text: str, *codes: str) -> str:
    """
    Wraps text in ANSI colour codes if the terminal supports them.

    Args:
        text:  The text to colour.
        codes: One or more Color.XXX codes to apply.

    Returns:
        Coloured string (or plain string if colour is unsupported).
    """
    if not USE_COLOR:
        return text
    prefix = "".join(codes)
    return f"{prefix}{text}{Color.RESET}"


# ---------------------------------------------------------------------------
# Banner & section headers
# ---------------------------------------------------------------------------

BANNER = r"""
  ╔═══════════════════════════════════════════════════════╗
  ║                                                       ║
  ║    🤖  AI  P R O M P T  G E N E R A T O R  🤖        ║
  ║                                                       ║
  ║    Craft perfectly structured prompts for any AI      ║
  ║                                                       ║
  ╚═══════════════════════════════════════════════════════╝
"""


def print_banner() -> None:
    """Prints the application banner."""
    print(c(BANNER, Color.BRIGHT_CYAN, Color.BOLD))


def print_section(title: str, icon: str = "▶") -> None:
    """Prints a styled section header."""
    width = 57
    bar   = "─" * width
    print()
    print(c(f"  {bar}", Color.CYAN))
    print(c(f"  {icon}  {title.upper()}", Color.BRIGHT_CYAN, Color.BOLD))
    print(c(f"  {bar}", Color.CYAN))
    print()


def print_success(message: str) -> None:
    print(c(f"\n  ✅  {message}", Color.BRIGHT_GREEN, Color.BOLD))


def print_warning(message: str) -> None:
    print(c(f"\n  ⚠️   {message}", Color.BRIGHT_YELLOW))


def print_error(message: str) -> None:
    print(c(f"\n  ❌  {message}", Color.BRIGHT_RED, Color.BOLD))


def print_info(message: str) -> None:
    print(c(f"  ℹ️   {message}", Color.CYAN))


def print_label(label: str, value: str) -> None:
    """Prints a key-value pair with consistent styling."""
    print(f"  {c(label + ':', Color.BRIGHT_YELLOW, Color.BOLD)}  {value}")


# ---------------------------------------------------------------------------
# Menu helpers
# ---------------------------------------------------------------------------

def print_menu_item(number: int | str, icon: str, label: str, description: str = "") -> None:
    """Prints a single formatted menu option."""
    num_str  = c(f"  [{number}]", Color.BRIGHT_YELLOW, Color.BOLD)
    icon_str = f"  {icon}"
    name_str = c(label, Color.BRIGHT_WHITE, Color.BOLD)
    if description:
        desc_str = c(f"       {description}", Color.DIM)
        print(f"{num_str} {icon_str}  {name_str}")
        print(desc_str)
    else:
        print(f"{num_str} {icon_str}  {name_str}")


def prompt_input(question: str) -> str:
    """Displays a styled input prompt and returns the stripped response."""
    arrow  = c("  ›", Color.BRIGHT_CYAN, Color.BOLD)
    label  = c(question, Color.BRIGHT_WHITE)
    cursor = c(" ❯ ", Color.BRIGHT_CYAN)
    print(f"\n{arrow}  {label}")
    return input(f"{cursor}").strip()


def prompt_choice(question: str, valid_range: range) -> int:
    """
    Prompts the user to pick a number from valid_range.
    Keeps asking until a valid integer is entered.
    """
    while True:
        raw = prompt_input(question)
        try:
            choice = int(raw)
            if choice in valid_range:
                return choice
            print_warning(f"Please enter a number between {valid_range.start} and {valid_range.stop - 1}.")
        except ValueError:
            print_warning("That doesn't look like a number. Try again.")


# ---------------------------------------------------------------------------
# Prompt output box
# ---------------------------------------------------------------------------

def print_prompt_box(prompt_text: str, metadata: dict) -> None:
    """
    Renders the final generated prompt inside a styled box with metadata.

    Args:
        prompt_text: The full assembled prompt string.
        metadata:    Dict with keys like 'topic', 'style', 'subtopic', etc.
    """
    width    = 61
    top      = "╔" + "═" * width + "╗"
    bottom   = "╚" + "═" * width + "╝"
    divider  = "╠" + "═" * width + "╣"
    empty    = "║" + " " * width + "║"
    side     = "║"

    def padded_line(text: str) -> str:
        """Pads a line to fit inside the box."""
        return f"{side} {text:<{width - 1}}{side}"

    print()
    print(c(top, Color.BRIGHT_CYAN))
    print(c(padded_line("  🤖  GENERATED PROMPT"), Color.BRIGHT_CYAN))
    print(c(divider, Color.BRIGHT_CYAN))

    # Metadata block
    for key, val in metadata.items():
        line = f"  {key.capitalize():<10}: {val}"
        print(c(padded_line(line), Color.CYAN))

    print(c(divider, Color.BRIGHT_CYAN))
    print(c(empty, Color.CYAN))

    # Word-wrap the prompt text to fit inside the box
    wrapper = textwrap.TextWrapper(width=width - 3)
    for raw_paragraph in prompt_text.split("\n"):
        if raw_paragraph.strip() == "":
            print(c(padded_line(""), Color.CYAN))
        else:
            for line in wrapper.wrap(raw_paragraph):
                print(c(padded_line(f"  {line}"), Color.CYAN))

    print(c(empty, Color.CYAN))
    print(c(bottom, Color.BRIGHT_CYAN))
    print()


def print_plain_prompt(prompt_text: str) -> None:
    """Prints the prompt as plain indented text (for copy/paste)."""
    print()
    print(c("  ── PLAIN TEXT (copy-friendly) " + "─" * 28, Color.DIM))
    print()
    for line in prompt_text.split("\n"):
        print(f"  {line}")
    print()
    print(c("  " + "─" * 58, Color.DIM))
    print()
