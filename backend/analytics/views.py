from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from collections import Counter
from datetime import datetime, timedelta

from candidates.models import Candidate, MatchResult, Resume
from jobs.models import Job


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        total_candidates = Candidate.objects.count()
        active_jobs = Job.objects(is_active=True, is_archived=False).count()
        total_resumes = Resume.objects.count()
        match_results = MatchResult.objects()
        avg_match = 0
        if match_results.count():
            avg_match = sum(m.overall_match for m in match_results) / match_results.count()
        interviews = Candidate.objects(status='interview').count()
        selected = Candidate.objects(status='selected').count()

        return Response({
            'success': True,
            'dashboard': {
                'total_candidates': total_candidates,
                'active_job_openings': active_jobs,
                'total_resumes': total_resumes,
                'average_match_score': round(avg_match, 1),
                'interviews_scheduled': interviews,
                'selected_candidates': selected,
            },
            'charts': _build_dashboard_charts(),
        })


def _build_dashboard_charts():
    candidates = list(Candidate.objects())
    all_skills = []
    for c in candidates:
        all_skills.extend(c.skills)
    skill_counts = Counter(all_skills).most_common(15)

    match_scores = [m.overall_match for m in MatchResult.objects()]
    histogram = _build_histogram(match_scores, bins=[0, 20, 40, 60, 80, 100])

    exp_distribution = _build_histogram(
        [c.experience_years for c in candidates],
        bins=[0, 1, 3, 5, 8, 12, 20],
        labels=['0-1', '1-3', '3-5', '5-8', '8-12', '12+'],
    )

    pipeline = {
        'new': Candidate.objects(status='new').count(),
        'screening': Candidate.objects(status='screening').count(),
        'interview': Candidate.objects(status='interview').count(),
        'selected': Candidate.objects(status='selected').count(),
        'rejected': Candidate.objects(status='rejected').count(),
    }

    upload_trends = _resume_upload_trends()

    return {
        'skill_distribution': [{'skill': s, 'count': c} for s, c in skill_counts],
        'match_score_histogram': histogram,
        'experience_distribution': exp_distribution,
        'hiring_pipeline': pipeline,
        'top_skills': [{'skill': s, 'count': c} for s, c in skill_counts[:10]],
        'resume_upload_trends': upload_trends,
    }


def _build_histogram(values, bins, labels=None):
    if not values:
        return []
    if labels is None:
        labels = [f'{bins[i]}-{bins[i+1]}' for i in range(len(bins) - 1)]
    counts = [0] * (len(bins) - 1)
    for v in values:
        for i in range(len(bins) - 1):
            if bins[i] <= v < bins[i + 1]:
                counts[i] += 1
                break
        else:
            if v >= bins[-1]:
                counts[-1] += 1
    return [{'range': labels[i], 'count': counts[i]} for i in range(len(labels))]


def _resume_upload_trends():
    trends = []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        count = Resume.objects(created_at__gte=start, created_at__lt=end).count()
        trends.append({'date': start.strftime('%Y-%m-%d'), 'count': count})
    return trends


class AnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        candidates = list(Candidate.objects())
        all_skills = []
        for c in candidates:
            all_skills.extend(c.skills)
        top_skills = Counter(all_skills).most_common(20)

        all_missing = []
        for m in MatchResult.objects():
            all_missing.extend(m.missing_skills)
        missing_skills = Counter(all_missing).most_common(15)

        total = Candidate.objects.count()
        selected = Candidate.objects(status='selected').count()
        selection_rate = round((selected / total * 100) if total else 0, 1)

        exp_values = [c.experience_years for c in candidates if c.experience_years]
        avg_experience = round(sum(exp_values) / len(exp_values), 1) if exp_values else 0

        ats_values = [c.ats_score for c in candidates if c.ats_score]
        avg_resume_score = round(sum(ats_values) / len(ats_values), 1) if ats_values else 0

        dept_hiring = {}
        for job in Job.objects():
            count = Candidate.objects(job_id=str(job.id)).count()
            dept = job.department or 'General'
            dept_hiring[dept] = dept_hiring.get(dept, 0) + count

        monthly_trends = []
        for i in range(5, -1, -1):
            month_start = datetime.utcnow().replace(day=1) - timedelta(days=30 * i)
            month_end = month_start + timedelta(days=30)
            hired = Candidate.objects(
                status='selected',
                created_at__gte=month_start,
                created_at__lt=month_end,
            ).count()
            monthly_trends.append({
                'month': month_start.strftime('%b %Y'),
                'hired': hired,
                'applied': Candidate.objects(created_at__gte=month_start, created_at__lt=month_end).count(),
            })

        funnel = {
            'applied': total,
            'screened': Candidate.objects(status__in=['screening', 'interview', 'selected']).count(),
            'interviewed': Candidate.objects(status__in=['interview', 'selected']).count(),
            'selected': selected,
        }

        return Response({
            'success': True,
            'analytics': {
                'top_skills': [{'skill': s, 'count': c} for s, c in top_skills],
                'missing_skills': [{'skill': s, 'count': c} for s, c in missing_skills],
                'hiring_funnel': funnel,
                'selection_rate': selection_rate,
                'average_experience': avg_experience,
                'average_resume_score': avg_resume_score,
                'department_wise_hiring': [
                    {'department': k, 'count': v} for k, v in dept_hiring.items()
                ],
                'monthly_hiring_trends': monthly_trends,
            },
        })
