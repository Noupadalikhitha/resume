from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password

from accounts.models import User
from jobs.models import Job
from candidates.models import (
    Candidate, EducationEntry, ExperienceEntry, MatchResult, ProjectEntry,
)
from ai.matching_engine import compute_match_scores, generate_recommendation
from candidates.management.commands._seed_helpers import _build_resume_text


SAMPLE_JOBS = [
    {
        'title': 'Senior Python Developer',
        'company': 'TechCorp Inc.',
        'department': 'Engineering',
        'description': 'We are looking for a Senior Python Developer to build scalable backend systems using Django, FastAPI, and cloud technologies. You will design REST APIs, work with MongoDB and PostgreSQL, and deploy services on AWS.',
        'required_skills': ['Python', 'Django', 'REST API', 'MongoDB', 'Git'],
        'preferred_skills': ['FastAPI', 'AWS', 'Docker', 'Redis', 'Celery'],
        'experience_min': 3,
        'experience_max': 8,
        'education': 'Bachelor in Computer Science or related field',
        'salary_min': 90000,
        'salary_max': 140000,
        'location': 'San Francisco, CA',
        'employment_type': 'full-time',
    },
    {
        'title': 'Full Stack Engineer',
        'company': 'StartupHub',
        'department': 'Product',
        'description': 'Join our fast-growing startup as a Full Stack Engineer. Build React frontends and Django backends. Experience with TypeScript, Tailwind CSS, and CI/CD pipelines required.',
        'required_skills': ['React', 'TypeScript', 'Django', 'JavaScript', 'SQL'],
        'preferred_skills': ['Tailwind CSS', 'Docker', 'AWS', 'GraphQL'],
        'experience_min': 2,
        'experience_max': 6,
        'education': 'BS in Computer Science',
        'salary_min': 80000,
        'salary_max': 120000,
        'location': 'Remote',
        'employment_type': 'remote',
    },
    {
        'title': 'ML Engineer',
        'company': 'AI Labs',
        'department': 'Research',
        'description': 'Build and deploy machine learning models for NLP and computer vision. Work with PyTorch, TensorFlow, and MLOps pipelines.',
        'required_skills': ['Python', 'Machine Learning', 'PyTorch', 'TensorFlow', 'NLP'],
        'preferred_skills': ['AWS', 'Docker', 'Kubernetes', 'MLOps', 'Scikit-learn'],
        'experience_min': 2,
        'experience_max': 7,
        'education': 'MS in Computer Science or ML',
        'salary_min': 100000,
        'salary_max': 160000,
        'location': 'New York, NY',
        'employment_type': 'full-time',
    },
]

SAMPLE_CANDIDATES = [
    {
        'name': 'Alex Johnson',
        'email': 'alex.johnson@email.com',
        'phone': '+1-555-0101',
        'linkedin': 'linkedin.com/in/alexjohnson',
        'github': 'github.com/alexjohnson',
        'skills': ['Python', 'Django', 'FastAPI', 'MongoDB', 'AWS', 'Docker', 'Redis', 'Git'],
        'experience_years': 5,
        'education': [{'description': 'BS Computer Science, Stanford University', 'degree': 'BS'}],
        'experience': [{'description': 'Senior Backend Developer at Google - Built scalable APIs serving 1M+ requests/day using Python and Django.', 'years': 5}],
        'projects': [{'description': 'Built a real-time analytics dashboard using FastAPI, React, and MongoDB with 99.9% uptime.'}],
        'certifications': ['AWS Solutions Architect', 'Python Professional Certificate'],
        'status': 'interview',
    },
    {
        'name': 'Sarah Chen',
        'email': 'sarah.chen@email.com',
        'phone': '+1-555-0102',
        'linkedin': 'linkedin.com/in/sarahchen',
        'github': 'github.com/sarahchen',
        'skills': ['React', 'TypeScript', 'Node.js', 'Django', 'PostgreSQL', 'Tailwind CSS', 'GraphQL'],
        'experience_years': 4,
        'education': [{'description': 'BS Software Engineering, MIT', 'degree': 'BS'}],
        'experience': [{'description': 'Full Stack Developer at Meta - Led development of internal tools using React and Django.', 'years': 4}],
        'projects': [{'description': 'Created an open-source component library with 2K+ GitHub stars using React and TypeScript.'}],
        'certifications': ['Meta Frontend Developer Certificate'],
        'status': 'screening',
    },
    {
        'name': 'Michael Rodriguez',
        'email': 'm.rodriguez@email.com',
        'phone': '+1-555-0103',
        'github': 'github.com/mrodriguez',
        'skills': ['Python', 'Machine Learning', 'PyTorch', 'TensorFlow', 'NLP', 'Pandas', 'Scikit-learn'],
        'experience_years': 3,
        'education': [{'description': 'MS Machine Learning, Carnegie Mellon', 'degree': 'MS'}],
        'experience': [{'description': 'ML Engineer at OpenAI - Developed NLP models for text classification and sentiment analysis.', 'years': 3}],
        'projects': [{'description': 'Built a resume parsing system using BERT and spaCy achieving 95% accuracy.'}],
        'certifications': ['TensorFlow Developer Certificate', 'Deep Learning Specialization'],
        'status': 'new',
    },
    {
        'name': 'Emily Watson',
        'email': 'emily.w@email.com',
        'phone': '+1-555-0104',
        'linkedin': 'linkedin.com/in/emilywatson',
        'skills': ['Java', 'Spring Boot', 'Kubernetes', 'Docker', 'AWS', 'Microservices', 'CI/CD'],
        'experience_years': 7,
        'education': [{'description': 'BS Computer Engineering, UC Berkeley', 'degree': 'BS'}],
        'experience': [{'description': 'Lead Software Engineer at Amazon - Architected microservices on AWS handling 10K RPS.', 'years': 7}],
        'projects': [{'description': 'Designed event-driven architecture using Kafka and Kubernetes for real-time processing.'}],
        'certifications': ['AWS DevOps Professional', 'CKA Certified Kubernetes Administrator'],
        'status': 'selected',
    },
    {
        'name': 'David Kim',
        'email': 'david.kim@email.com',
        'phone': '+1-555-0105',
        'github': 'github.com/davidkim',
        'skills': ['JavaScript', 'React', 'Vue.js', 'Node.js', 'Express.js', 'MongoDB', 'HTML', 'CSS'],
        'experience_years': 2,
        'education': [{'description': 'BS Information Technology, Georgia Tech', 'degree': 'BS'}],
        'experience': [{'description': 'Frontend Developer at Shopify - Built e-commerce UI components with React.', 'years': 2}],
        'projects': [{'description': 'Developed a task management app with React, Node.js, and MongoDB.'}],
        'certifications': [],
        'status': 'new',
    },
    {
        'name': 'Priya Patel',
        'email': 'priya.patel@email.com',
        'phone': '+1-555-0106',
        'linkedin': 'linkedin.com/in/priyapatel',
        'github': 'github.com/priyapatel',
        'skills': ['Python', 'Django', 'React', 'PostgreSQL', 'Docker', 'Git', 'Agile', 'Scrum'],
        'experience_years': 4,
        'education': [{'description': 'BTech Computer Science, IIT Delhi', 'degree': 'BTech'}],
        'experience': [{'description': 'Software Engineer at Microsoft - Full stack development with Django and React.', 'years': 4}],
        'projects': [{'description': 'Built an ATS system with AI-powered resume screening using Django and React.'}],
        'certifications': ['Azure Developer Associate'],
        'status': 'interview',
    },
]


class Command(BaseCommand):
    help = 'Seed database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        admin = User.objects(email='admin@resumescreening.com').first()
        if not admin:
            admin = User(
                email='admin@resumescreening.com',
                password=make_password('Admin@123'),
                first_name='Admin',
                last_name='User',
                role='admin',
                company='ResumeScreening Inc.',
            )
            admin.save()
            self.stdout.write(self.style.SUCCESS('Created admin user: admin@resumescreening.com / Admin@123'))

        hr = User.objects(email='hr@resumescreening.com').first()
        if not hr:
            hr = User(
                email='hr@resumescreening.com',
                password=make_password('HR@123456'),
                first_name='Jane',
                last_name='Smith',
                role='hr',
                company='TechCorp Inc.',
                department='Human Resources',
            )
            hr.save()
            self.stdout.write(self.style.SUCCESS('Created HR user: hr@resumescreening.com / HR@123456'))

        jobs = []
        for job_data in SAMPLE_JOBS:
            existing = Job.objects(title=job_data['title'], company=job_data['company']).first()
            if existing:
                jobs.append(existing)
                continue
            job = Job(**job_data, created_by=str(admin.id))
            job.save()
            jobs.append(job)
            self.stdout.write(f'  Created job: {job.title}')

        for i, cand_data in enumerate(SAMPLE_CANDIDATES):
            if Candidate.objects(email=cand_data['email']).first():
                continue

            raw_text = _build_resume_text(cand_data)
            candidate = Candidate(
                name=cand_data['name'],
                email=cand_data['email'],
                phone=cand_data.get('phone', ''),
                linkedin=cand_data.get('linkedin', ''),
                github=cand_data.get('github', ''),
                skills=cand_data['skills'],
                education=[EducationEntry(**e) for e in cand_data.get('education', [])],
                experience=[ExperienceEntry(**e) for e in cand_data.get('experience', [])],
                experience_years=cand_data['experience_years'],
                projects=[ProjectEntry(**p) for p in cand_data.get('projects', [])],
                certifications=cand_data.get('certifications', []),
                raw_text=raw_text,
                status=cand_data.get('status', 'new'),
                job_id=str(jobs[i % len(jobs)].id),
                uploaded_by=str(hr.id),
                ats_score=75 + (i * 3) % 20,
            )
            candidate.save()

            job = jobs[i % len(jobs)]
            candidate_data = {
                'name': candidate.name,
                'raw_text': raw_text,
                'skills': candidate.skills,
                'experience_years': candidate.experience_years,
                'education': cand_data.get('education', []),
                'projects': cand_data.get('projects', []),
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
            rec = generate_recommendation(candidate_data, scores, job_data)

            MatchResult(
                candidate_id=str(candidate.id),
                job_id=str(job.id),
                overall_match=scores['overall_match'],
                semantic_similarity=scores['semantic_similarity'],
                skill_match=scores['skill_match'],
                experience_match=scores['experience_match'],
                education_match=scores['education_match'],
                project_relevance=scores['project_relevance'],
                certification_match=scores['certification_match'],
                recommendation=scores['recommendation'],
                missing_skills=scores['missing_skills'],
                strengths=rec['strengths'],
                weaknesses=rec['weaknesses'],
                interview_readiness=rec['interview_readiness'],
                hiring_recommendation=rec['hiring_recommendation'],
                summary=rec['summary'],
            ).save()

            candidate.match_score = scores['overall_match']
            candidate.save()
            self.stdout.write(f'  Created candidate: {candidate.name} (match: {scores["overall_match"]}%)')

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
