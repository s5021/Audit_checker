import io
import fitz  # pymupdf
from docx import Document
import openpyxl
from fastapi import UploadFile


class DocumentParser:

    async def parse_pdf(self, file: UploadFile) -> str:
        contents = await file.read()
        doc = fitz.open(stream=contents, filetype="pdf")
        text_parts = []
        for page in doc:
            text = page.get_text()
            if text.strip():
                text_parts.append(text.strip())
        return "\n".join(text_parts)

    async def parse_word(self, file: UploadFile) -> str:
        contents = await file.read()
        doc = Document(io.BytesIO(contents))
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    text_parts.append(row_text)
        return "\n".join(text_parts)

    async def parse_excel(self, file: UploadFile) -> str:
        contents = await file.read()
        wb = openpyxl.load_workbook(io.BytesIO(contents), read_only=True, data_only=True)
        text_parts = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            text_parts.append(f"[Sheet: {sheet_name}]")
            for row in ws.iter_rows(values_only=True):
                row_text = " | ".join(
                    str(cell).strip() for cell in row
                    if cell is not None and str(cell).strip()
                )
                if row_text:
                    text_parts.append(row_text)
        return "\n".join(text_parts)

    async def parse_file(self, file: UploadFile) -> str:
        """Auto-detects file type and parses accordingly."""
        ext = file.filename.rsplit(".", 1)[-1].lower()
        if ext == "pdf":
            return await self.parse_pdf(file)
        elif ext in ("docx", "doc"):
            return await self.parse_word(file)
        elif ext in ("xlsx", "xls"):
            return await self.parse_excel(file)
        else:
            raise ValueError(f"Unsupported file type: .{ext}")


parser = DocumentParser()