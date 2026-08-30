import re

class TextCleaner:
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Replace non-breaking spaces and tabs with regular spaces
        text = text.replace("\xa0", " ").replace("\t", "    ")

        # Collapse more than two consecutive newlines into two
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Collapse multiple inline spaces into a single space, while preserving line breaks
        lines = []
        for line in text.split("\n"):
            cleaned_line = re.sub(r"[ ]{2,}", " ", line).strip()
            lines.append(cleaned_line)

        cleaned_text = "\n".join(lines).strip()
        return cleaned_text
