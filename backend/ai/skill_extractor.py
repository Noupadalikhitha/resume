import re
import logging

from ai.skill_dictionary import ALL_SKILLS, SKILL_CATEGORIES, SKILL_TO_CATEGORY

logger = logging.getLogger(__name__)

_nlp = None


def get_nlp():
    global _nlp
    if _nlp is None:
        try:
            import spacy
            _nlp = spacy.load('en_core_web_sm')
        except OSError:
            logger.warning('spaCy model not found, using regex-only skill extraction')
            _nlp = False
    return _nlp if _nlp else None


def extract_skills(text: str) -> dict:
    text_lower = text.lower()
    found_skills = []
    categories = {cat: [] for cat in SKILL_CATEGORIES}

    for skill in ALL_SKILLS:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            cat = SKILL_TO_CATEGORY.get(skill.lower(), 'other')
            if cat in categories:
                categories[cat].append(skill)

    nlp = get_nlp()
    if nlp:
        doc = nlp(text[:100000])
        for ent in doc.ents:
            if ent.label_ in ('ORG', 'PRODUCT', 'WORK_OF_ART'):
                ent_text = ent.text.strip()
                if ent_text.lower() in SKILL_TO_CATEGORY:
                    skill_name = next(
                        (s for s in ALL_SKILLS if s.lower() == ent_text.lower()), None
                    )
                    if skill_name and skill_name not in found_skills:
                        found_skills.append(skill_name)

    return {
        'skills': sorted(set(found_skills)),
        'skill_categories': {k: v for k, v in categories.items() if v},
        'skill_count': len(set(found_skills)),
    }
