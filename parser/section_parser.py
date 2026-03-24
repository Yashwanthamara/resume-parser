def split_sections(lines):
    sections = {
        "header": [],
        "experience": [],
        "education": [],
        "skills": []
    }

    current = "header"

    for line in lines:
        l = line.lower().strip()

        if any(k in l for k in [
            "experience", "work experience", "professional experience"
        ]):
            current = "experience"
            continue

        elif any(k in l for k in [
            "education", "academic", "qualification"
        ]):
            current = "education"
            continue

        elif any(k in l for k in [
            "skills", "technical skills", "core skills"
        ]):
            current = "skills"
            continue

        # 🔥 HARD STOP: prevent mixing
        if "education" in l:
            current = "education"

        sections[current].append(line)

    return sections