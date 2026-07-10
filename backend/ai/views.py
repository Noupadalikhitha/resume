from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.ats_scorer import calculate_ats_score
from ai.interview_generator import generate_interview_questions
from ai.matching_engine import compute_match_scores, generate_recommendation, semantic_search
from candidates.models import Candidate, InterviewQuestion, MatchResult
from candidates.serializers import MatchResultSerializer
from candidates.views import _run_matching
from jobs.models import Job


class InterviewQuestionsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        candidate_id = request.data.get('candidate_id')
        job_id = request.data.get('job_id', '')
        difficulty = request.data.get('difficulty', 'medium')
        count = int(request.data.get('count', 10))

        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'success': False, 'error': 'Candidate not found'},
                            status=status.HTTP_404_NOT_FOUND)

        job_data = {}
        if job_id:
            try:
                job = Job.objects.get(id=job_id)
                job_data = {
                    'required_skills': job.required_skills,
                    'preferred_skills': job.preferred_skills,
                    'description': job.description,
                }
            except Job.DoesNotExist:
                pass

        resume_data = {'skills': candidate.skills}
        questions = generate_interview_questions(resume_data, job_data, difficulty, count)

        record = InterviewQuestion(
            candidate_id=candidate_id,
            job_id=job_id,
            questions=questions,
            difficulty=difficulty,
            created_by=str(request.user.id),
        )
        record.save()

        return Response({'success': True, 'questions': questions})


class ResumeImproveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        candidate_id = request.data.get('candidate_id')
        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'success': False, 'error': 'Candidate not found'},
                            status=status.HTTP_404_NOT_FOUND)

        parsed = {
            'raw_text': candidate.raw_text,
            'sections': {},
            'skills': candidate.skills,
            'email': candidate.email,
            'phone': candidate.phone,
            'github': candidate.github,
            'certifications': candidate.certifications,
        }
        ats = calculate_ats_score(parsed)
        return Response({'success': True, 'ats_score': ats})


class JobMatchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        job_id = request.data.get('job_id')
        if not job_id:
            return Response({'success': False, 'error': 'job_id required'},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response({'success': False, 'error': 'Job not found'},
                            status=status.HTTP_404_NOT_FOUND)

        candidates = Candidate.objects()
        results = []
        for candidate in candidates:
            match = _run_matching(candidate, job_id)
            if match:
                results.append(MatchResultSerializer(match).data)

        results.sort(key=lambda x: x['overall_match'], reverse=True)
        return Response({'success': True, 'rankings': results, 'count': len(results)})


class SemanticSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get('query', '')
        top_k = int(request.data.get('top_k', 10))
        if not query:
            return Response({'success': False, 'error': 'query required'},
                            status=status.HTTP_400_BAD_REQUEST)

        candidates = list(Candidate.objects())
        texts = [c.raw_text[:5000] for c in candidates]
        ids = [str(c.id) for c in candidates]

        results = semantic_search(query, texts, ids, top_k)
        enriched = []
        for r in results:
            try:
                c = Candidate.objects.get(id=r['candidate_id'])
                enriched.append({
                    **r,
                    'name': c.name,
                    'skills': c.skills[:10],
                    'experience_years': c.experience_years,
                })
            except Candidate.DoesNotExist:
                continue

        return Response({'success': True, 'results': enriched, 'query': query})


class HRChatbotView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        question = request.data.get('question', '').lower()
        if not question:
            return Response({'success': False, 'error': 'question required'},
                            status=status.HTTP_400_BAD_REQUEST)

        candidates = list(Candidate.objects())

        if 'python' in question and 'developer' in question:
            filtered = [c for c in candidates if any('python' in s.lower() for s in c.skills)]
            filtered.sort(key=lambda x: x.match_score, reverse=True)
            return Response({
                'success': True,
                'answer': f'Found {len(filtered)} Python developers.',
                'candidates': [{'id': str(c.id), 'name': c.name, 'skills': c.skills[:5],
                                'match_score': c.match_score} for c in filtered[:10]],
            })

        skills_to_find = []
        for skill in ['docker', 'aws', 'react', 'django', 'kubernetes', 'javascript', 'java']:
            if skill in question:
                skills_to_find.append(skill)

        if skills_to_find:
            filtered = candidates
            for skill in skills_to_find:
                filtered = [c for c in filtered if any(skill in s.lower() for s in c.skills)]
            filtered.sort(key=lambda x: x.match_score, reverse=True)
            return Response({
                'success': True,
                'answer': f'Found {len(filtered)} candidates with {", ".join(skills_to_find)} experience.',
                'candidates': [{'id': str(c.id), 'name': c.name, 'skills': c.skills[:8],
                                'match_score': c.match_score} for c in filtered[:10]],
            })

        if 'top' in question:
            n = 10
            for word in question.split():
                if word.isdigit():
                    n = int(word)
            top = sorted(candidates, key=lambda x: x.match_score, reverse=True)[:n]
            return Response({
                'success': True,
                'answer': f'Top {len(top)} candidates by match score.',
                'candidates': [{'id': str(c.id), 'name': c.name, 'match_score': c.match_score,
                                'skills': c.skills[:5]} for c in top],
            })

        results = semantic_search(question, [c.raw_text[:3000] for c in candidates],
                                  [str(c.id) for c in candidates], 5)
        return Response({
            'success': True,
            'answer': f'Found {len(results)} relevant candidates for your query.',
            'candidates': results,
        })
