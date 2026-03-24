class ReadingOrder:

    @staticmethod
    def reconstruct(blocks):
        if not blocks:
            return []

        # 🔥 STEP 1: Sort top → bottom FIRST
        blocks = sorted(blocks, key=lambda b: (b["y0"], b["x0"]))

        # 🔥 STEP 2: Group into rows (horizontal bands)
        rows = []
        row_threshold = 15

        for block in blocks:
            placed = False

            for row in rows:
                if abs(row["y"] - block["y0"]) < row_threshold:
                    row["blocks"].append(block)
                    placed = True
                    break

            if not placed:
                rows.append({
                    "y": block["y0"],
                    "blocks": [block]
                })

        # 🔥 STEP 3: Sort each row LEFT → RIGHT
        final_lines = []

        for row in sorted(rows, key=lambda r: r["y"]):
            sorted_row = sorted(row["blocks"], key=lambda b: b["x0"])

            for b in sorted_row:
                final_lines.append(b["text"])

        return final_lines