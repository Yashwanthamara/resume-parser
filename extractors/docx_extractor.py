from docx import Document

class DOCXExtractor:
    def __init__(self, file_path):
        self.file_path = file_path

    def extract(self):
        doc = Document(self.file_path)
        data = []

        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()
            if text:
                data.append({
                    "text": text,
                    "index": i
                })

        return data