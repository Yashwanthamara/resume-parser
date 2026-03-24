import re

class HeaderParser:

    @staticmethod
    def extract_email(text):
        match = re.search(r'\S+@\S+', text)
        return match.group(0) if match else ""

    @staticmethod
    def extract_phone(text):
        match = re.search(r'(\+?\d[\d\s\-]{8,}|\+?\d[\d\s\-Xx]{8,}|\+?\d{10,})', text)
        return match.group(0).strip() if match else ""

    @staticmethod
    def extract_linkedin(text):
        match = re.search(r'(linkedin\.com/in/[^\s]+)', text)
        return match.group(0) if match else ""

    @staticmethod
    def extract_name(lines):
     for line in lines[:8]:  # check only top area

        line_clean = line.strip().lower()

        # ❌ Skip unwanted headings
        if line_clean in [
            "professional summary",
            "summary",
            "experience",
            "education",
            "skills"
        ]:
            continue

        # ❌ Skip emails, links
        if "@" in line or "linkedin" in line.lower() or "http" in line.lower():
            continue

        # ❌ Skip numeric lines
        if any(char.isdigit() for char in line):
            continue

        # ✅ Valid name
        if 2 <= len(line.split()) <= 4:
            return line.strip()

     return ""

    @staticmethod
    def parse(lines):
        full_text = "\n".join(lines)

        return {
            "full_name": HeaderParser.extract_name(lines),
            "email": HeaderParser.extract_email(full_text),
            "phone": HeaderParser.extract_phone(full_text),
            "linkedin": HeaderParser.extract_linkedin(full_text)
        }