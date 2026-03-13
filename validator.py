# =============================================================================
# utils/validator.py
# Input validation helpers — keep messy validation logic out of main.py.
# =============================================================================


def validate_topic_name(name: str) -> tuple[bool, str]:
    """
    Validates a freeform topic name entered by the user.

    Returns:
        (is_valid: bool, error_message: str)
    """
    name = name.strip()
    if not name:
        return False, "Topic name cannot be empty."
    if len(name) < 2:
        return False, "Topic name must be at least 2 characters."
    if len(name) > 80:
        return False, "Topic name must be 80 characters or fewer."
    return True, ""


def validate_audience(audience: str) -> tuple[bool, str]:
    """
    Validates a custom audience string.

    Returns:
        (is_valid: bool, error_message: str)
    """
    audience = audience.strip()
    if not audience:
        return False, "Audience description cannot be empty."
    if len(audience) < 3:
        return False, "Audience description must be at least 3 characters."
    if len(audience) > 100:
        return False, "Audience description must be 100 characters or fewer."
    return True, ""


def sanitize_filename(name: str) -> str:
    """
    Removes characters that are unsafe in filenames.

    Args:
        name: Raw string to use as a filename.

    Returns:
        A safe filename string (spaces replaced with underscores).
    """
    # Characters not allowed in filenames on Windows/Linux/macOS
    invalid_chars = r'\/:*?"<>|'
    safe = name.strip().lower()
    safe = safe.replace(" ", "_")
    for ch in invalid_chars:
        safe = safe.replace(ch, "")
    # Collapse multiple underscores
    while "__" in safe:
        safe = safe.replace("__", "_")
    return safe[:60]  # Cap at 60 chars to avoid overly long filenames
