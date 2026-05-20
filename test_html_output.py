import html
import re

def _inline_markdown(text: str) -> str:
    # Extract bold text and replace with proper HTML tags
    parts = []
    last_end = 0
    
    for match in re.finditer(r"\*\*(.+?)\*\*", text):
        # Add non-bold text before this match
        if match.start() > last_end:
            parts.append(('text', text[last_end:match.start()]))
        # Add bold text
        parts.append(('bold', match.group(1)))
        last_end = match.end()
    
    # Add remaining text
    if last_end < len(text):
        parts.append(('text', text[last_end:]))
    
    # Build result with proper escaping
    result = ""
    for part_type, content in parts:
        if part_type == 'text':
            result += html.escape(content)
        else:  # bold
            result += f"<strong>{html.escape(content)}</strong>"
    
    return result

# Test cases
test_texts = [
    "Normal text with **bold** content",
    "Multiple **bold one** and **bold two**",
    "Text with <special> characters & symbols",
]

for text in test_texts:
    result = _inline_markdown(text)
    print(f"Input:  {text}")
    print(f"Output: {result}")
    print()
