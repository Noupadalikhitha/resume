def _build_resume_text(cand):
    lines = [
        cand['name'],
        cand.get('email', ''),
        cand.get('phone', ''),
        '',
        'SKILLS',
        ', '.join(cand['skills']),
        '',
        'EXPERIENCE',
    ]
    for exp in cand.get('experience', []):
        lines.append(exp.get('description', ''))
    lines.append('')
    lines.append('EDUCATION')
    for edu in cand.get('education', []):
        lines.append(edu.get('description', ''))
    lines.append('')
    lines.append('PROJECTS')
    for proj in cand.get('projects', []):
        lines.append(proj.get('description', ''))
    if cand.get('certifications'):
        lines.append('')
        lines.append('CERTIFICATIONS')
        lines.extend(cand['certifications'])
    return '\n'.join(lines)
