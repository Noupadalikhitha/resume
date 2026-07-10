SKILL_CATEGORIES = {
    'programming_languages': [
        'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C#', 'Go', 'Rust',
        'Ruby', 'PHP', 'Swift', 'Kotlin', 'Scala', 'R', 'MATLAB', 'Perl', 'Shell',
        'Bash', 'PowerShell', 'SQL', 'HTML', 'CSS', 'Dart', 'Elixir', 'Haskell',
    ],
    'frameworks': [
        'React', 'Angular', 'Vue.js', 'Next.js', 'Django', 'Flask', 'FastAPI',
        'Spring Boot', 'Express.js', 'Node.js', 'Ruby on Rails', 'Laravel',
        'ASP.NET', 'TensorFlow', 'PyTorch', 'Keras', 'Scikit-learn', 'Pandas',
        'NumPy', 'Tailwind CSS', 'Bootstrap', 'Svelte', 'NestJS', 'GraphQL',
    ],
    'databases': [
        'MongoDB', 'PostgreSQL', 'MySQL', 'Redis', 'Elasticsearch', 'SQLite',
        'Oracle', 'Cassandra', 'DynamoDB', 'MariaDB', 'Neo4j', 'Firebase',
        'Supabase', 'CouchDB', 'InfluxDB',
    ],
    'cloud_platforms': [
        'AWS', 'Azure', 'Google Cloud', 'GCP', 'Heroku', 'DigitalOcean',
        'Cloudflare', 'Vercel', 'Netlify', 'IBM Cloud', 'Alibaba Cloud',
    ],
    'devops': [
        'Docker', 'Kubernetes', 'Jenkins', 'CI/CD', 'Terraform', 'Ansible',
        'GitHub Actions', 'GitLab CI', 'ArgoCD', 'Helm', 'Prometheus', 'Grafana',
        'Nginx', 'Apache', 'Linux', 'Vagrant', 'Puppet', 'Chef',
    ],
    'machine_learning': [
        'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision',
        'Reinforcement Learning', 'Neural Networks', 'Transformers', 'BERT',
        'GPT', 'LLM', 'MLOps', 'Feature Engineering', 'Model Deployment',
        'Hugging Face', 'LangChain', 'OpenAI', 'RAG', 'Fine-tuning',
    ],
    'data_science': [
        'Data Analysis', 'Data Visualization', 'Statistics', 'A/B Testing',
        'ETL', 'Data Pipeline', 'Apache Spark', 'Hadoop', 'Tableau', 'Power BI',
        'Looker', 'Jupyter', 'Data Warehousing', 'Big Data', 'Data Mining',
    ],
    'operating_systems': [
        'Linux', 'Windows', 'macOS', 'Unix', 'Ubuntu', 'CentOS', 'Debian',
    ],
    'version_control': [
        'Git', 'GitHub', 'GitLab', 'Bitbucket', 'SVN', 'Mercurial',
    ],
    'soft_skills': [
        'Leadership', 'Communication', 'Teamwork', 'Problem Solving',
        'Critical Thinking', 'Agile', 'Scrum', 'Project Management',
        'Time Management', 'Mentoring', 'Collaboration', 'Presentation',
    ],
}

ALL_SKILLS = []
SKILL_TO_CATEGORY = {}
for category, skills in SKILL_CATEGORIES.items():
    for skill in skills:
        ALL_SKILLS.append(skill)
        SKILL_TO_CATEGORY[skill.lower()] = category
