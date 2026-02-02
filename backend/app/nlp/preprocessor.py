import re
from typing import List, Tuple


class TextPreprocessor:
    """Preprocesses raw contract text for analysis."""

    SECTION_PATTERNS = [
        r"(?:^|\n)\s*(\d+\.(?:\d+\.?)*)\s+([A-Z][^\n]+)",
        r"(?:^|\n)\s*((?:ARTICLE|SECTION|CLAUSE)\s+\w+)[:\.\s]+([^\n]+)",
        r"(?:^|\n)\s*([IVXLCDM]+\.)\s+([A-Z][^\n]+)",
        r"(?:^|\n)\s*\(([a-z])\)\s+([^\n]+)",
    ]

    NOISE_PATTERNS = [
        r"\f",
        r"\x0c",
        r"_{3,}",
        r"-{3,}",
        r"={3,}",
        r"\[PAGE \d+\]",
        r"Page \d+ of \d+",
    ]

    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        for pattern in self.NOISE_PATTERNS:
            text = re.sub(pattern, "", text)
        text = re.sub(r"\r\n", "\n", text)
        text = re.sub(r"\r", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        lines = text.split("\n")
        cleaned_lines = [line.strip() for line in lines]
        text = "\n".join(cleaned_lines)
        return text.strip()

    def split_into_sections(self, text: str) -> List[dict]:
        sections = []
        combined_pattern = "|".join(f"({p})" for p in self.SECTION_PATTERNS)
        matches = list(re.finditer(combined_pattern, text, re.MULTILINE))

        if not matches:
            paragraphs = self._split_into_paragraphs(text)
            for i, para in enumerate(paragraphs):
                if para.strip():
                    sections.append({
                        "section_number": str(i + 1),
                        "title": None,
                        "text": para.strip(),
                        "start_char": text.find(para),
                        "end_char": text.find(para) + len(para),
                    })
            return sections

        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            section_text = text[start:end].strip()

            section_number = None
            title = None
            for group_idx in range(1, len(match.groups()) + 1):
                g = match.group(group_idx)
                if g is not None:
                    if section_number is None:
                        section_number = g.strip()
                    elif title is None:
                        title = g.strip()

            if section_number is None:
                section_number = str(i + 1)

            header_match = re.match(r"[^\n]+\n", section_text)
            body = section_text[header_match.end():].strip() if header_match else section_text

            sections.append({
                "section_number": section_number,
                "title": title,
                "text": body if body else section_text,
                "start_char": start,
                "end_char": end,
            })

        return sections

    def _split_into_paragraphs(self, text: str) -> List[str]:
        paragraphs = re.split(r"\n\s*\n", text)
        return [p.strip() for p in paragraphs if p.strip() and len(p.strip()) > 20]

    def extract_header_info(self, text: str) -> dict:
        header_info = {
            "title": None,
            "date": None,
            "parties": [],
        }

        first_section = text[:min(2000, len(text))]

        title_patterns = [
            r"(?:^|\n)\s*([A-Z][A-Z\s]{5,}(?:AGREEMENT|CONTRACT|LICENSE|LEASE|TERMS))\s*(?:\n|$)",
            r"(?:^|\n)\s*((?:Master\s+)?(?:Service|License|Lease|Employment|Non-Disclosure)\s+Agreement)\s*(?:\n|$)",
        ]
        for pattern in title_patterns:
            match = re.search(pattern, first_section, re.IGNORECASE)
            if match:
                header_info["title"] = match.group(1).strip()
                break

        date_patterns = [
            r"(?:dated?|effective(?:\s+date)?|as\s+of)\s*:?\s*(\w+\s+\d{1,2},?\s+\d{4})",
            r"(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})",
            r"(\d{1,2}\s+\w+\s+\d{4})",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, first_section, re.IGNORECASE)
            if match:
                header_info["date"] = match.group(1).strip()
                break

        party_patterns = [
            r"(?:between|by\s+and\s+between)\s+(.+?)\s+(?:and|&)\s+(.+?)(?:\.|,|\n)",
            r'"([^"]+)"\s*\((?:the\s+)?"(?:Company|Employer|Licensor|Landlord|Provider|Vendor|Client|Contractor)"\)',
        ]
        for pattern in party_patterns:
            match = re.search(pattern, first_section, re.IGNORECASE)
            if match:
                for g in match.groups():
                    if g:
                        party = re.sub(r"\s+", " ", g.strip())
                        if len(party) < 200:
                            header_info["parties"].append(party)
                break

        return header_info

    def normalize_for_comparison(self, text: str) -> str:
        text = self.clean_text(text)
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def get_word_tokens(self, text: str) -> List[Tuple[str, int, int]]:
        tokens = []
        for match in re.finditer(r"\S+", text):
            tokens.append((match.group(), match.start(), match.end()))
        return tokens
