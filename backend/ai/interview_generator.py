import random


QUESTION_TEMPLATES = {
    'easy': [
        'Explain the concept of {skill} and its primary use cases.',
        'What is the difference between {skill_a} and {skill_b}?',
        'Describe how you would use {skill} in a basic project.',
        'What are the key features of {skill}?',
        'Explain JWT Authentication and how it works.',
        'What is REST API and what are its principles?',
        'Describe the MVC architecture pattern.',
        'What is the difference between SQL and NoSQL databases?',
    ],
    'medium': [
        'Difference between {skill_a} and {skill_b} — when would you choose each?',
        'How would you implement authentication in a {skill} application?',
        'Explain how {skill} handles data persistence and caching.',
        'Design a simple CRUD API using {skill}. What endpoints would you create?',
        'How do you handle error handling and logging in {skill}?',
        'Explain the concept of middleware in {skill} frameworks.',
        'How would you optimize database queries in a {skill} application?',
        'Describe your experience with testing in {skill} projects.',
    ],
    'hard': [
        'Design a scalable REST API that handles 10K requests per second using {skill}.',
        'How would you implement a distributed caching strategy with {skill}?',
        'Design a microservices architecture using {skill} and explain service communication.',
        'Implement Binary Search and analyze its time complexity.',
        'How would you design a real-time notification system using {skill}?',
        'Explain how you would migrate a monolithic {skill} app to microservices.',
        'Design a CI/CD pipeline for a {skill} application with zero-downtime deployments.',
        'How would you implement rate limiting and circuit breakers in a {skill} API?',
    ],
}


def generate_interview_questions(
    resume_data: dict,
    job_data: dict,
    difficulty: str = 'medium',
    count: int = 10,
) -> list:
    skills = list(set(
        resume_data.get('skills', []) +
        job_data.get('required_skills', []) +
        job_data.get('preferred_skills', []),
    ))

    if not skills:
        skills = ['Python', 'JavaScript', 'Django', 'React', 'SQL']

    templates = QUESTION_TEMPLATES.get(difficulty, QUESTION_TEMPLATES['medium'])
    questions = []
    used = set()

    for template in templates:
        if len(questions) >= count:
            break
        skill = random.choice(skills)
        skill_b = random.choice([s for s in skills if s != skill] or skills)
        question = template.format(skill=skill, skill_a=skill, skill_b=skill_b)
        if question not in used:
            used.add(question)
            questions.append({
                'question': question,
                'difficulty': difficulty,
                'related_skills': [skill, skill_b],
                'category': _categorize_question(question),
            })

    while len(questions) < count:
        skill = random.choice(skills)
        q = f'Tell me about a challenging project where you used {skill}. What was your approach?'
        if q not in used:
            used.add(q)
            questions.append({
                'question': q,
                'difficulty': difficulty,
                'related_skills': [skill],
                'category': 'behavioral',
            })

    return questions[:count]


def _categorize_question(question: str) -> str:
    q_lower = question.lower()
    if any(w in q_lower for w in ['design', 'architect', 'scalable', 'implement']):
        return 'system_design'
    if any(w in q_lower for w in ['difference', 'explain', 'what is', 'describe']):
        return 'technical'
    if 'experience' in q_lower or 'project' in q_lower:
        return 'behavioral'
    return 'technical'
