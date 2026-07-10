import re
import logging
from pathlib import Path

import fitz
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return '\n'.join(text_parts)


def extract_text_from_docx(file_path: str) -> str:
    doc = DocxDocument(file_path)
    return '\n'.join(p.text for p in doc.paragraphs)


def extract_text(file_path: str) -> str:
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    if ext in ('.docx', '.doc'):
        return extract_text_from_docx(file_path)
    raise ValueError(f'Unsupported file format: {ext}')


def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s@.\-+(),/#&]', ' ', text)
    return text.strip()


EMAIL_PATTERN = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
PHONE_PATTERN = re.compile(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}')
LINKEDIN_PATTERN = re.compile(r'linkedin\.com/in/[\w-]+', re.I)
GITHUB_PATTERN = re.compile(r'github\.com/[\w-]+', re.I)
URL_PATTERN = re.compile(r'https?://[\w./\-?=&%#]+', re.I)


def extract_contact_info(text: str) -> dict:
    emails = EMAIL_PATTERN.findall(text)
    phones = PHONE_PATTERN.findall(text)
    linkedin = LINKEDIN_PATTERN.findall(text)
    github = GITHUB_PATTERN.findall(text)
    urls = URL_PATTERN.findall(text)
    portfolio = [u for u in urls if 'linkedin' not in u.lower() and 'github' not in u.lower()]

    return {
        'email': emails[0] if emails else '',
        'phone': phones[0] if phones else '',
        'linkedin': linkedin[0] if linkedin else '',
        'github': github[0] if github else '',
        'portfolio': portfolio[0] if portfolio else '',
    }


def extract_name(text: str) -> str:
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if EMAIL_PATTERN.search(line) or PHONE_PATTERN.search(line):
            continue
        if len(line.split()) <= 4 and len(line) < 50 and not line.startswith('http'):
            if not any(kw in line.lower() for kw in ['resume', 'curriculum', 'cv', 'objective']):
                return line
    return lines[0] if lines else 'Unknown Candidate'


SECTION_KEYWORDS = {
    'education': ['education', 'academic', 'qualification', 'degree', 'university', 'college'],
    'experience': ['experience', 'employment', 'work history', 'professional experience', 'career'],
    'projects': ['projects', 'personal projects', 'key projects', 'portfolio projects'],
    'skills': ['skills', 'technical skills', 'core competencies', 'technologies'],
    'certifications': ['certifications', 'certificates', 'licenses', 'credentials'],
    'achievements': ['achievements', 'awards', 'honors', 'accomplishments'],
    'internships': ['internships', 'internship'],
    'publications': ['publications', 'research', 'papers'],
    'languages': ['languages', 'language proficiency'],
}


def extract_sections(text: str) -> dict:
    lines = text.split('\n')
    sections = {key: [] for key in SECTION_KEYWORDS}
    current_section = None

    for line in lines:
        line_lower = line.strip().lower()
        matched = False
        for section, keywords in SECTION_KEYWORDS.items():
            if any(kw in line_lower for kw in keywords) and len(line.strip()) < 60:
                current_section = section
                matched = True
                break
        if not matched and current_section and line.strip():
            sections[current_section].append(line.strip())

    return {k: '\n'.join(v) for k, v in sections.items() if v}


def parse_experience(experience_text: str) -> list:
    if not experience_text:
        return []
    entries = re.split(r'\n(?=[A-Z][\w\s&]+(?:\||\s{2,}|\d{4}))', experience_text)
    results = []
    for entry in entries[:10]:
        entry = entry.strip()
        if len(entry) > 20:
            years = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', entry, re.I)
            results.append({
                'description': entry[:500],
                'years': int(years[0]) if years else 0,
            })
    return results


def parse_education(education_text: str) -> list:
    if not education_text:
        return []
    entries = []
    for line in education_text.split('\n'):
        line = line.strip()
        if len(line) > 10:
            degree_match = re.search(
                r"(B\.?S\.?|B\.?A\.?|M\.?S\.?|M\.?A\.?|Ph\.?D\.?|B\.?Tech|M\.?Tech|MBA|B\.?E\.?|M\.?E\.?)",
                line, re.I,
            )
            entries.append({
                'description': line,
                'degree': degree_match.group(0) if degree_match else '',
            })
    return entries[:5]


def parse_projects(projects_text: str) -> list:
    if not projects_text:
        return []
    entries = re.split(r'\n(?=[•\-\*]|\d+\.)', projects_text)
    return [{'description': e.strip()[:400]} for e in entries if len(e.strip()) > 15][:8]


def estimate_total_experience(experience_entries: list, text: str) -> float:
    if experience_entries:
        return max(e.get('years', 0) for e in experience_entries) or len(experience_entries) * 1.5
    years_found = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', text, re.I)
    if years_found:
        return float(max(int(y) for y in years_found))
    return 0.0
