from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
import io
import re


def extract_text_from_pdf(pdf_file):
    """
    Membaca teks dari file PDF yang diupload.
    pdf_file: InMemoryUploadedFile dari Django
    """
    try:
        # Baca konten file ke bytes
        pdf_bytes = pdf_file.read()
        pdf_stream = io.BytesIO(pdf_bytes)
        
        laparams = LAParams(
            line_margin=0.5,
            word_margin=0.1,
            char_margin=2.0,
            all_texts=True
        )
        
        text = extract_text(pdf_stream, laparams=laparams)
        
        # Reset pointer jika perlu dibaca lagi
        pdf_file.seek(0)
        
        if not text or len(text.strip()) < 50:
            return None, "PDF tidak dapat dibaca. Pastikan PDF bukan hasil scan/gambar."
        
        text = re.sub(r'\(cid:\d+\)', '', text)

        text = re.sub(r'[ \t]{2,}', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()
        
        return text.strip(), None
        
    except Exception as e:
        return None, f"Error membaca PDF: {str(e)}"