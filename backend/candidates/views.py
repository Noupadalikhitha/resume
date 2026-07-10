import hashlib
import logging
import os
import uuid

from django.conf import settings
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.activity import ActivityLog
from ai.ats_scorer import calculate_ats_score
from ai.matching_engine import compute_match_scores, generate_recommendation
from ai.resume_parser import (
    clean_text, extract_contact_info, extract_name, extract_sections,
    extract_text, parse_education, parse_experience, parse_projects,
    estimate_total_experience,
)
from ai.skill_extractor import extract_skills
from candidates.models import (
    Candidate, EducationEntry, ExperienceEntry, MatchResult,
    ProjectEntry, Resume,
)
from candidates.serializers import (
    CandidateSerializer, MatchResultSerializer, validate_resume_file,
)
from jobs.models import Job

logger = logging.getLogger(__name__)


def process_resume_file(file, user_id, job_id=None):
    validate_resume_file(file)

    upload_dir = settings.MEDIA_ROOT / 'resumes'
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = os.path.splitext(file.name)[1].lower()
    file_id = str(uuid.uuid4())
    file_path = upload_dir / f'{file_id}{ext}'

    with open(file_path, 'wb+') as dest:
        for chunk in file.chunks():
            dest.write(chunk)

    raw_text = extract_text(str(file_path))
    cleaned = clean_text(raw_text)
    contact = extract_contact_info(raw_text)
    name = extract_name(raw_text)
    sections = extract_sections(raw_text)
    skills_data = extract_skills(raw_text)

    experience_entries = parse_experience(sections.get('experience', ''))
    education_entries = parse_education(sections.get('education', ''))
    project_entries = parse_projects(sections.get('projects', ''))
    exp_years = estimate_total_experience(experience_entries, raw_text)

    content_hash = hashlib.md5(cleaned.encode()).hexdigest()
    duplicate = _check_duplicate(content_hash, contact.get('email', ''))

    resume = Resume(
        candidate_id='',
        file_name=file.name,
        file_path=str(file_path),
        file_type=ext.lstrip('.'),
        file_size=file.size,
        raw_text=raw_text,
        uploaded_by=user_id,
    )

    parsed_for_ats = {
        'raw_text': raw_text,
        'sections': sections,
        'skills': skills_data['skills'],
        'email': contact.get('email', ''),
        'phone': contact.get('phone', ''),
        'github': contact.get('github', ''),
        'certifications': sections.get('certifications', '').split('\n'),
    }
    ats_result = calculate_ats_score(parsed_for_ats)

    candidate = Candidate(
        name=name,
        email=contact.get('email', ''),
        phone=contact.get('phone', ''),
        linkedin=contact.get('linkedin', ''),
        github=contact.get('github', ''),
        portfolio=contact.get('portfolio', ''),
        skills=skills_data['skills'],
        skill_categories=skills_data['skill_categories'],
        education=[EducationEntry(**e) for e in education_entries],
        experience=[ExperienceEntry(**e) for e in experience_entries],
        experience_years=exp_years,
        projects=[ProjectEntry(**p) for p in project_entries],
        certifications=[c.strip() for c in sections.get('certifications', '').split('\n') if c.strip()],
        languages=[l.strip() for l in sections.get('languages', '').split('\n') if l.strip()],
        achievements=[a.strip() for a in sections.get('achievements', '').split('\n') if a.strip()],
        internships=[i.strip() for i in sections.get('internships', '').split('\n') if i.strip()],
        publications=[p.strip() for p in sections.get('publications', '').split('\n') if p.strip()],
        raw_text=raw_text,
        ats_score=ats_result['overall_ats_score'],
        job_id=job_id or '',
        is_duplicate=duplicate is not None,
        duplicate_of=duplicate or '',
        uploaded_by=user_id,
    )
    candidate.save()

    resume.candidate_id = str(candidate.id)
    resume.save()
    candidate.resume_id = str(resume.id)
    candidate.save()

    if job_id:
        _run_matching(candidate, job_id)

    return candidate, ats_result


def _check_duplicate(content_hash, email):
    if email:
        existing = Candidate.objects(email=email).first()
        if existing:
            return str(existing.id)
    return None


def _run_matching(candidate, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        return None

    candidate_data = {
        'name': candidate.name,
        'raw_text': candidate.raw_text,
        'skills': candidate.skills,
        'experience_years': candidate.experience_years,
        'education': [{'description': e.description, 'degree': e.degree} for e in candidate.education],
        'projects': [{'description': p.description} for p in candidate.projects],
        'certifications': candidate.certifications,
    }
    job_data = {
        'description': job.description,
        'required_skills': job.required_skills,
        'preferred_skills': job.preferred_skills,
        'experience_min': job.experience_min,
        'experience_max': job.experience_max,
        'education': job.education,
    }

    scores = compute_match_scores(candidate_data, job_data)
    recommendation = generate_recommendation(candidate_data, scores, job_data)

    match = MatchResult(
        candidate_id=str(candidate.id),
        job_id=job_id,
        overall_match=scores['overall_match'],
        semantic_similarity=scores['semantic_similarity'],
        skill_match=scores['skill_match'],
        experience_match=scores['experience_match'],
        education_match=scores['education_match'],
        project_relevance=scores['project_relevance'],
        certification_match=scores['certification_match'],
        recommendation=scores['recommendation'],
        missing_skills=scores['missing_skills'],
        strengths=recommendation['strengths'],
        weaknesses=recommendation['weaknesses'],
        interview_readiness=recommendation['interview_readiness'],
        hiring_recommendation=recommendation['hiring_recommendation'],
        summary=recommendation['summary'],
    )
    match.save()

    candidate.match_score = scores['overall_match']
    candidate.save()
    return match


class ResumeUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        files = request.FILES.getlist('files') or ([request.FILES.get('file')] if request.FILES.get('file') else [])
        if not files:
            return Response({'success': False, 'error': 'No files provided'},
                            status=status.HTTP_400_BAD_REQUEST)

        job_id = request.data.get('job_id', '')
        results = []
        errors = []

        for file in files:
            try:
                candidate, ats = process_resume_file(file, str(request.user.id), job_id or None)
                ActivityLog(
                    user_id=str(request.user.id),
                    action='upload_resume',
                    resource_type='candidate',
                    resource_id=str(candidate.id),
                ).save()
                results.append({
                    'candidate': CandidateSerializer(candidate).data,
                    'ats_score': ats,
                })
            except Exception as e:
                logger.exception('Resume upload failed for %s', file.name)
                errors.append({'file': file.name, 'error': str(e)})

        return Response({
            'success': len(results) > 0,
            'uploaded': results,
            'errors': errors,
            'count': len(results),
        }, status=status.HTTP_201_CREATED if results else status.HTTP_400_BAD_REQUEST)


class CandidateListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = Candidate.objects
        sort = request.query_params.get('sort', '-match_score')
        job_id = request.query_params.get('job_id')
        status_filter = request.query_params.get('status')
        search = request.query_params.get('search', '')
        skills = request.query_params.getlist('skills')
        min_experience = request.query_params.get('min_experience')
        max_experience = request.query_params.get('max_experience')
        education = request.query_params.get('education')
        location = request.query_params.get('location')
        certification = request.query_params.get('certification')

        if job_id:
            queryset = queryset.filter(job_id=job_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if search:
            queryset = queryset.filter(
                __raw__={'$or': [
                    {'name': {'$regex': search, '$options': 'i'}},
                    {'email': {'$regex': search, '$options': 'i'}},
                    {'skills': {'$regex': search, '$options': 'i'}},
                ]}
            )
        if skills:
            for skill in skills:
                queryset = queryset.filter(skills__icontains=skill)
        if min_experience:
            queryset = queryset.filter(experience_years__gte=float(min_experience))
        if max_experience:
            queryset = queryset.filter(experience_years__lte=float(max_experience))
        if education:
            queryset = queryset.filter(
                __raw__={'education.description': {'$regex': education, '$options': 'i'}}
            )
        if location:
            queryset = queryset.filter(location__icontains=location)
        if certification:
            queryset = queryset.filter(certifications__icontains=certification)

        sort_field = sort.lstrip('-')
        order = '-' if sort.startswith('-') else ''
        valid_sorts = ['match_score', 'experience_years', 'created_at', 'name', 'ats_score']
        if sort_field in valid_sorts:
            candidates = queryset.order_by(f'{order}{sort_field}')
        else:
            candidates = queryset.order_by('-match_score')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start = (page - 1) * page_size
        total = candidates.count()
        page_candidates = candidates[start:start + page_size]

        return Response({
            'success': True,
            'count': total,
            'page': page,
            'page_size': page_size,
            'results': CandidateSerializer(page_candidates, many=True).data,
        })


class CandidateDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, candidate_id):
        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'success': False, 'error': 'Candidate not found'},
                            status=status.HTTP_404_NOT_FOUND)

        match = MatchResult.objects(candidate_id=candidate_id).order_by('-overall_match').first()
        resume = Resume.objects(candidate_id=candidate_id).first()

        return Response({
            'success': True,
            'candidate': CandidateSerializer(candidate).data,
            'match_result': MatchResultSerializer(match).data if match else None,
            'resume': {
                'id': str(resume.id) if resume else None,
                'file_name': resume.file_name if resume else None,
                'file_type': resume.file_type if resume else None,
            } if resume else None,
        })

    def patch(self, request, candidate_id):
        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'success': False, 'error': 'Candidate not found'},
                            status=status.HTTP_404_NOT_FOUND)
        if 'status' in request.data:
            candidate.status = request.data['status']
            candidate.save()
        return Response({'success': True, 'candidate': CandidateSerializer(candidate).data})


class MatchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        candidate_id = request.data.get('candidate_id')
        job_id = request.data.get('job_id')
        if not candidate_id or not job_id:
            return Response({'success': False, 'error': 'candidate_id and job_id required'},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'success': False, 'error': 'Candidate not found'},
                            status=status.HTTP_404_NOT_FOUND)
        match = _run_matching(candidate, job_id)
        if not match:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)
        return Response({'success': True, 'match_result': MatchResultSerializer(match).data})
