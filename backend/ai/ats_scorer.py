import re


def calculate_ats_score(parsed_data: dict) -> dict:
    text = parsed_data.get('raw_text', '')
    sections = parsed_data.get('sections', {})
    skills = parsed_data.get('skills', [])

    formatting_score = _score_formatting(text)
    keyword_score = _score_keywords(text, skills)
    readability_score = _score_readability(text)
    completeness_score = _score_completeness(sections, parsed_data)
    length_score = _score_length(text)

    overall = (
        formatting_score * 0.15 +
        keyword_score * 0.30 +
        readability_score * 0.20 +
        completeness_score * 0.25 +
        length_score * 0.10
    )

    suggestions = _generate_suggestions(
        formatting_score, keyword_score, readability_score,
        completeness_score, length_score, parsed_data,
    )

    return {
        'overall_ats_score': round(overall, 1),
        'formatting': round(formatting_score, 1),
        'keyword_optimization': round(keyword_score, 1),
        'readability': round(readability_score, 1),
        'section_completeness': round(completeness_score, 1),
        'resume_length': round(length_score, 1),
        'suggestions': suggestions,
    }


def _score_formatting(text: str) -> float:
    score = 70.0
    if re.search(r'[•\-\*]\s', text):
        score += 10
    if not re.search(r'[\|\{\}\[\]<>]', text):
        score += 10
    lines = text.split('\n')
    if any(len(l.strip()) > 5 for l in lines[:10]):
        score += 10
    return min(100, score)


def _score_keywords(text: str, skills: list) -> float:
    if not skills:
        return 30.0
    score = min(100, len(skills) * 8)
    text_lower = text.lower()
    action_verbs = ['developed', 'implemented', 'designed', 'led', 'managed',
                    'created', 'built', 'optimized', 'automated', 'deployed']
    verb_count = sum(1 for v in action_verbs if v in text_lower)
    score += min(20, verb_count * 3)
    return min(100, score)


def _score_readability(text: str) -> float:
    words = text.split()
    if not words:
        return 0
    avg_word_len = sum(len(w) for w in words) / len(words)
    score = 80.0
    if avg_word_len > 8:
        score -= 15
    if avg_word_len < 4:
        score -= 10
    sentences = re.split(r'[.!?]+', text)
    long_sentences = sum(1 for s in sentences if len(s.split()) > 30)
    score -= min(20, long_sentences * 5)
    return max(0, min(100, score))


def _score_completeness(sections: dict, parsed_data: dict) -> float:
    required = ['experience', 'education', 'skills']
    score = 0
    for section in required:
        if sections.get(section) or parsed_data.get(section):
            score += 25
    if parsed_data.get('email'):
        score += 15
    if parsed_data.get('phone'):
        score += 10
    return min(100, score)


def _score_length(text: str) -> float:
    word_count = len(text.split())
    if 300 <= word_count <= 800:
        return 100.0
    if 200 <= word_count < 300 or 800 < word_count <= 1200:
        return 75.0
    if word_count < 200:
        return 40.0
    return 50.0


def _generate_suggestions(fmt, kw, read, comp, length, data) -> list:
    suggestions = []
    if kw < 70:
        suggestions.append('Add more relevant technical keywords and skills.')
    if comp < 70:
        suggestions.append('Include missing sections: experience, education, or skills.')
    if read < 70:
        suggestions.append('Improve readability with shorter sentences and bullet points.')
    if length < 70:
        wc = len(data.get('raw_text', '').split())
        if wc < 300:
            suggestions.append('Resume is too short. Add measurable achievements and project details.')
        else:
            suggestions.append('Resume is too long. Keep it concise (1-2 pages).')
    if not data.get('github'):
        suggestions.append('Include GitHub profile to showcase projects.')
    if not data.get('certifications'):
        suggestions.append('Add relevant certifications to strengthen your profile.')
    if fmt < 80:
        suggestions.append('Use consistent formatting with bullet points and clear section headers.')
    suggestions.append('Add measurable achievements with quantifiable results (e.g., "Increased performance by 40%").')
    suggestions.append('Mention cloud technologies if applicable (AWS, Azure, GCP).')
    return suggestions[:8]
