import fitz  # PyMuPDF

class PDFExtractor:
    def __init__(self, file_path):
        self.file_path = file_path

    def extract(self):
        doc = fitz.open(self.file_path)
        all_blocks = []

        for page_num, page in enumerate(doc):
            blocks = page.get_text("blocks")

            for block in blocks:
                x0, y0, x1, y1, text, *_ = block

                if text.strip():
                    all_blocks.append({
                        "text": text.strip(),
                        "x0": x0,
                        "y0": y0,
                        "x_center": (x0 + x1) / 2,
                        "page": page_num
                    })

        return all_blocks