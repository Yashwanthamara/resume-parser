import os
import json
import sys
import re
from flask import Flask, request, jsonify

from extractors.pdf_extractor import PDFExtractor
from extractors.docx_extractor import DOCXExtractor

app = Flask(__name__)

# ============================================================
# PARSE FILE
# ============================================================
def parse_resume(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        extractor = PDFExtractor(file_path)
        return extractor.extract()

    elif ext == ".docx":
        extractor = DOCXExtractor(file_path)
        data = extractor.extract()
        return [{"text": d["text"], "x_center": 0} for d in data]

    else:
        raise ValueError("Unsupported file format")


# ============================================================
# CLEANING
# ============================================================
def clean_text_block(text):
    if not text:
        return ""

    text = text.replace("\ufffd", "")
    text = re.sub(r'[\uf0b7\u2022\u25cf\u2023\u2043\u204c\u204d]', '•', text)
    text = "".join(char for char in text if char.isprintable() or char in "\n\t")

    return text.strip()


def clean_lines(lines):
    out = []
    for line in lines:
        for part in line.split("\n"):
            part = clean_text_block(part)

            if not part:
                continue

            if part.startswith(("•", "-", "*")):
                part = "• " + part.lstrip("•-* ").strip()

            out.append(part)
    return out


def clean_output(data):
    for exp in data.get("experience", []):
        if "description" in exp:
            exp["description"] = [clean_text_block(d) for d in exp["description"]]
    return data


# ============================================================
# SECTION SPLIT
# ============================================================
def split_sections(lines):
    sections = {"header": [], "skills": [], "experience": [], "education": []}
    current = "header"

    for line in lines:
        l = line.lower()
        if any(k in l for k in ["skills", "technical skills"]):
            current = "skills"
            continue
        elif any(k in l for k in ["experience", "work experience", "professional experience"]):
            current = "experience"
            continue
        elif any(k in l for k in ["education", "academic", "qualification"]):
            current = "education"
            continue
        sections[current].append(line)

    return sections


# ============================================================
# EXTRACTION
# ============================================================
def extract_header(lines):
    email, phone, linkedin, name = "", "", "", ""

    email_pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
    phone_pattern = r'(\+91[\-\s]?|0)?[6-9]\d{9}'
    linkedin_pattern = r'(https?://)?(www\.)?linkedin\.com/[^\s]+'

    for line in lines[:15]:
        if not email:
            m = re.search(email_pattern, line)
            if m: email = m.group()

        if not phone:
            m = re.search(phone_pattern, line)
            if m: phone = m.group()

        if not linkedin:
            m = re.search(linkedin_pattern, line.lower())
            if m: linkedin = m.group()

    for line in lines[:10]:
        l = line.strip()

        if not l or "@" in l or "linkedin" in l.lower():
            continue
        if any(char.isdigit() for char in l):
            continue

        words = l.split()
        if 2 <= len(words) <= 5:
            name = l
            break

    return name, email, phone, linkedin


def extract_skills(lines):
    skills = set()

    for line in lines:
        if ":" in line:
            parts = line.split(":", 1)[1]
            for skill in re.split(r',|\|', parts):
                skills.add(clean_text_block(skill))

    return list(skills)


def extract_experience(lines):
    exp = []
    current = {}

    for line in lines:
        if line.startswith("•"):
            if current:
                current.setdefault("description", []).append(line)
        else:
            if current:
                exp.append(current)
            current = {"role": line, "description": []}

    if current:
        exp.append(current)

    return exp


def extract_education(lines):
    return [line for line in lines if "college" in line.lower() or "university" in line.lower()]


# ============================================================
# API ROUTES
# ============================================================

@app.route("/")
def home():
    return "Resume Parser Running 🚀"


@app.route("/parse", methods=["POST"])
def parse_api():
    try:
        file = request.files["file"]

        # Save file temporarily
        file_path = f"temp_{file.filename}"
        file.save(file_path)

        blocks = parse_resume(file_path)
        lines = clean_lines([b["text"] for b in blocks])
        sections = split_sections(lines)

        name, email, phone, linkedin = extract_header(sections["header"])
        skills = extract_skills(sections["skills"])
        exp = extract_experience(sections["experience"])
        edu = extract_education(sections["education"])

        result = {
            "full_name": name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "skills": skills,
            "experience": exp,
            "education": edu
        }

        result = clean_output(result)

        os.remove(file_path)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)})


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)