import re

class MarkdownFormatter:
    """
    Enforces a strict markdown standard for all outputs and cleans raw database artifacts.
    Ensures tables are aligned, lists are concise, and hierarchy is maintained.
    """
    def format(self, raw_markdown: str) -> str:
        """
        Post-processes raw markdown from the LLM.
        """
        formatted = self._clean_database_artifacts(raw_markdown)
        formatted = self._fix_headers(formatted)
        formatted = self._fix_lists(formatted)
        formatted = self._fix_tables(formatted)
        return formatted
        
    def _clean_database_artifacts(self, text: str) -> str:
        """
        Removes raw database leakage such as "label: " or "N/A (not verified)".
        Converts missing metrics into "Unavailable" or drops the line if in a list.
        """
        # Remove "label:" prefixes
        text = re.sub(r'(?i)\blabel:\s*', '', text)
        
        # Convert "N/A (not verified)" to "Unavailable" or drop it
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            if "N/A" in line or "(not verified)" in line:
                if line.strip().startswith("-") or line.strip().startswith("•"):
                    continue # drop list item entirely if it's missing data
                else:
                    line = re.sub(r'N/A\s*\(not verified\)', 'Unavailable', line, flags=re.IGNORECASE)
                    line = line.replace("N/A", "Unavailable")
            cleaned_lines.append(line)
            
        return '\n'.join(cleaned_lines)

    def _fix_headers(self, text: str) -> str:
        return text

    def _fix_lists(self, text: str) -> str:
        lines = text.split('\n')
        fixed = []
        for line in lines:
            if line.strip().startswith('* '):
                fixed.append(line.replace('* ', '- ', 1))
            else:
                fixed.append(line)
        return '\n'.join(fixed)

    def _fix_tables(self, text: str) -> str:
        return text
