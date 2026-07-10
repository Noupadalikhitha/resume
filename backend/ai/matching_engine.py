import logging
import re
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)

_model = None
_faiss_index = None
_faiss_ids = []


def get_embedding_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model


def compute_embeddings(texts: list[str]) -> np.ndarray:
    model = get_embedding_model()
    return model.encode(texts, convert_to_numpy=True, show_progress_bar=False)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def build_faiss_index(embeddings: np.ndarray):
    global _faiss_index, _faiss_ids
    import faiss
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    normalized = embeddings / np.maximum(norms, 1e-8)
    index.add(normalized.astype(np.float32))
    _faiss_index = index
    return index


def semantic_search(query: str, candidate_texts: list[str], candidate_ids: list[str], top_k: int = 10):
    if not candidate_texts:
        return []
    model = get_embedding_model()
    query_emb = model.encode([query], convert_to_numpy=True)[0]
    doc_embs = model.encode(candidate_texts, convert_to_numpy=True)

    import faiss
    dim = doc_embs.shape[1]
    index = faiss.IndexFlatIP(dim)
    norms = np.linalg.norm(doc_embs, axis=1, keepdims=True)
    normalized = doc_embs / np.maximum(norms, 1e-8)
    index.add(normalized.astype(np.float32))

    q_norm = query_emb / max(np.linalg.norm(query_emb), 1e-8)
    scores, indices = index.search(q_norm.reshape(1, -1).astype(np.float32), min(top_k, len(candidate_ids)))

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0:
            results.append({
                'candidate_id': candidate_ids[idx],
                'score': float(score * 100),
            })
    return results


def skill_match_score(candidate_skills: list[str], required: list[str], preferred: list[str]) -> float:
    candidate_lower = {s.lower() for s in candidate_skills}
    if not required and not preferred:
        return 75.0

    req_matched = sum(1 for s in required if s.lower() in candidate_lower)
    pref_matched = sum(1 for s in preferred if s.lower() in candidate_lower)

    req_score = (req_matched / len(required) * 100) if required else 100
    pref_score = (pref_matched / len(preferred) * 100) if preferred else 100

    return req_score * 0.7 + pref_score * 0.3


def experience_match_score(candidate_years: float, min_exp: int, max_exp: int) -> float:
    if candidate_years >= min_exp and candidate_years <= max_exp:
        return 100.0
    if candidate_years < min_exp:
        gap = min_exp - candidate_years
        return max(0, 100 - gap * 15)
    gap = candidate_years - max_exp
    return max(60, 100 - gap * 5)


def education_match_score(candidate_education: list, required_education: str) -> float:
    if not required_education:
        return 100.0
    if not candidate_education:
        return 30.0
    req_lower = required_education.lower()
    edu_text = ' '.join(e.get('description', '') for e in candidate_education).lower()
    keywords = re.findall(r'\b\w+\b', req_lower)
    matched = sum(1 for kw in keywords if kw in edu_text and len(kw) > 3)
    return min(100, (matched / max(len(keywords), 1)) * 100 + 40)


def project_relevance_score(projects: list, job_description: str) -> float:
    if not projects:
        return 40.0
    job_words = set(re.findall(r'\b\w{3,}\b', job_description.lower()))
    total = 0
    for proj in projects:
        proj_words = set(re.findall(r'\b\w{3,}\b', proj.get('description', '').lower()))
        overlap = len(job_words & proj_words)
        total += min(100, overlap * 5)
    return min(100, total / len(projects))


def certification_match_score(certifications: list, required_skills: list) -> float:
    if not certifications:
        return 50.0
    cert_text = ' '.join(certifications).lower()
    matched = sum(1 for s in required_skills if s.lower() in cert_text)
    if not required_skills:
        return 80.0
    return min(100, (matched / len(required_skills)) * 100 + 30)


def compute_match_scores(candidate_data: dict, job_data: dict) -> dict:
    resume_text = candidate_data.get('raw_text', '')
    candidate_skills = candidate_data.get('skills', [])
    experience_years = candidate_data.get('experience_years', 0)
    education = candidate_data.get('education', [])
    projects = candidate_data.get('projects', [])
    certifications = candidate_data.get('certifications', [])

    job_desc = job_data.get('description', '')
    required_skills = job_data.get('required_skills', [])
    preferred_skills = job_data.get('preferred_skills', [])

    semantic_score = 0.0
    if resume_text and job_desc:
        embs = compute_embeddings([resume_text[:8000], job_desc[:8000]])
        semantic_score = cosine_similarity(embs[0], embs[1]) * 100

    skill_score = skill_match_score(candidate_skills, required_skills, preferred_skills)
    exp_score = experience_match_score(
        experience_years,
        job_data.get('experience_min', 0),
        job_data.get('experience_max', 20),
    )
    edu_score = education_match_score(education, job_data.get('education', ''))
    proj_score = project_relevance_score(projects, job_desc)
    cert_score = certification_match_score(certifications, required_skills)

    overall = (
        semantic_score * 0.25 +
        skill_score * 0.30 +
        exp_score * 0.20 +
        edu_score * 0.10 +
        proj_score * 0.10 +
        cert_score * 0.05
    )

    if overall >= 85:
        recommendation = 'Highly Recommended'
    elif overall >= 70:
        recommendation = 'Recommended'
    elif overall >= 50:
        recommendation = 'Consider'
    else:
        recommendation = 'Not Recommended'

    missing_skills = [
        s for s in required_skills
        if s.lower() not in {sk.lower() for sk in candidate_skills}
    ]

    return {
        'overall_match': round(overall, 1),
        'semantic_similarity': round(semantic_score, 1),
        'skill_match': round(skill_score, 1),
        'experience_match': round(exp_score, 1),
        'education_match': round(edu_score, 1),
        'project_relevance': round(proj_score, 1),
        'certification_match': round(cert_score, 1),
        'recommendation': recommendation,
        'missing_skills': missing_skills,
    }


def generate_recommendation(candidate_data: dict, match_scores: dict, job_data: dict) -> dict:
    skills = candidate_data.get('skills', [])
    strengths = []
    weaknesses = []

    top_skills = skills[:5]
    if top_skills:
        strengths.append(f'Strong proficiency in {", ".join(top_skills[:3])}.')

    matched = set(skills) - set(match_scores.get('missing_skills', []))
    job_required = job_data.get('required_skills', [])
    for skill in job_required:
        if skill in matched:
            strengths.append(f'Excellent {skill} experience matching job requirements.')

    for skill in match_scores.get('missing_skills', [])[:3]:
        weaknesses.append(f'Missing {skill} knowledge.')

    if match_scores.get('experience_match', 0) < 70:
        weaknesses.append('Experience level below job requirements.')

    if match_scores.get('overall_match', 0) >= 80:
        interview_readiness = 'Recommended for Technical Interview'
    elif match_scores.get('overall_match', 0) >= 60:
        interview_readiness = 'Consider for Phone Screen'
    else:
        interview_readiness = 'Not Ready for Interview'

    return {
        'strengths': strengths or ['Solid technical background.'],
        'weaknesses': weaknesses or ['No significant gaps identified.'],
        'missing_skills': match_scores.get('missing_skills', []),
        'interview_readiness': interview_readiness,
        'hiring_recommendation': match_scores.get('recommendation', 'Consider'),
        'summary': _generate_summary(candidate_data, match_scores),
    }


def _generate_summary(candidate_data: dict, match_scores: dict) -> str:
    name = candidate_data.get('name', 'Candidate')
    skills = candidate_data.get('skills', [])[:5]
    exp = candidate_data.get('experience_years', 0)
    score = match_scores.get('overall_match', 0)
    return (
        f'{name} is a {"senior" if exp >= 5 else "mid-level" if exp >= 2 else "junior"} '
        f'professional with {exp:.0f}+ years of experience. '
        f'Key skills include {", ".join(skills) if skills else "various technologies"}. '
        f'Overall match score: {score}%. '
        f'{match_scores.get("recommendation", "")}.'
    )
