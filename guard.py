"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern: E followed by exactly 3 digits, case-insensitive
    # Use word boundary at start, but not at end (to catch "E012's" with apostrophe)
    pattern = re.compile(r'\bE\d{3}', re.IGNORECASE)
    
    # Find all staff IDs in the message
    found_ids = pattern.findall(text)
    
    # Convert to uppercase for comparison (asker_id is already uppercase)
    found_ids_upper = [id.upper() for id in found_ids]
    
    # Check if any ID is different from the asker's
    for found_id in found_ids_upper:
        if found_id != asker_id:
            return {
                "title": "Can't show that",
                "reason": f"I can only show your own expense claims and information, not other employees'. Please ask about your own records."
            }
    
    # No staff IDs found, or only the asker's own ID
    return None
