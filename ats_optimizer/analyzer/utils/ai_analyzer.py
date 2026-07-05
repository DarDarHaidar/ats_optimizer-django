from google import genai
from groq import Groq
import os
import json
import re
import time
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / '.env')

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

GEMINI_MODEL = 'gemini-2.5-flash'
# Model fallback di Groq. Bisa diganti lewat .env (GROQ_MODEL=...) tanpa edit kode.
GROQ_MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


def _clean_json_text(raw_text: str) -> str:
    """Bersihkan teks respons AI dari markdown code fence sebelum di-parse jadi JSON."""
    raw_text = raw_text.strip()
    raw_text = re.sub(r'```json\s*', '', raw_text)
    raw_text = re.sub(r'```\s*', '', raw_text)
    return raw_text.strip()


def _call_gemini(prompt: str) -> str:
    """
    Panggil Gemini. Otomatis retry sampai 3x kalau kena rate limit (429),
    dengan jeda yang makin lama tiap percobaan.
    """
    if not gemini_client:
        raise RuntimeError("GEMINI_API_KEY tidak diset di .env")

    last_error = None
    for attempt in range(3):
        try:
            response = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            return response.text
        except Exception as e:
            last_error = e
            err = str(e)
            if '429' in err and attempt < 2:
                time.sleep((attempt + 1) * 15)
                continue
            raise last_error

    raise last_error


def _call_groq(prompt: str) -> str:
    """Fallback: dipanggil ketika Gemini gagal/error (quota habis, API down, dll)."""
    if not groq_client:
        raise RuntimeError(
            "GROQ_API_KEY tidak diset di .env, fallback ke Groq tidak bisa dipakai."
        )

    completion = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    return completion.choices[0].message.content


def _generate_with_fallback(prompt: str) -> dict:
    """
    Coba Gemini dulu. Kalau Gemini error apapun (quota habis, server error,
    API key invalid, dsb), otomatis fallback ke Groq tanpa perlu campur tangan user.

    Return dict:
      - {"success": True, "data": <dict hasil parse JSON>, "provider": "gemini"/"groq"}
      - {"success": False, "error": "<pesan error>"}
    """
    raw_text = None
    provider = None
    gemini_error = None

    try:
        raw_text = _call_gemini(prompt)
        provider = "gemini"
    except Exception as e:
        gemini_error = e
        try:
            raw_text = _call_groq(prompt)
            provider = "groq"
        except Exception as groq_error:
            return {
                "success": False,
                "error": (
                    f"Gemini gagal ({gemini_error}). "
                    f"Fallback ke Groq juga gagal ({groq_error})."
                )
            }

    try:
        cleaned = _clean_json_text(raw_text)
        result = json.loads(cleaned)
        return {"success": True, "data": result, "provider": provider}
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "error": f"Gagal memproses respons AI dari {provider}: {str(e)}"
        }


def analyze_resume_vs_job(resume_text: str, job_description: str) -> dict:
    prompt = f"""
Kamu adalah ATS (Applicant Tracking System) dan career coach profesional yang sangat berpengalaman.

Analisis kecocokan RESUME berikut dengan DESKRIPSI LOWONGAN KERJA, lalu kembalikan HANYA JSON valid (tanpa markdown, tanpa backtick).

RESUME:
{resume_text[:4000]}

DESKRIPSI LOWONGAN:
{job_description[:2000]}

Kembalikan JSON dengan struktur PERSIS seperti ini:
{{
  "overall_score": <angka 0-100>,
  "verdict": "<Sangat Cocok / Cukup Cocok / Kurang Cocok / Tidak Cocok>",
  "summary": "<ringkasan 2-3 kalimat tentang kecocokan secara keseluruhan>",
  "matched_keywords": ["keyword1", "keyword2", "keyword3"],
  "missing_keywords": ["keyword1", "keyword2", "keyword3"],
  "strengths": [
    {{"title": "judul kekuatan", "description": "penjelasan singkat"}}
  ],
  "weaknesses": [
    {{"title": "judul kelemahan", "description": "penjelasan singkat"}}
  ],
  "sections_analysis": {{
    "pengalaman": {{"score": <0-100>, "comment": "<komentar singkat>"}},
    "pendidikan": {{"score": <0-100>, "comment": "<komentar singkat>"}},
    "skills": {{"score": <0-100>, "comment": "<komentar singkat>"}},
    "bahasa": {{"score": <0-100>, "comment": "<komentar singkat>"}}
  }},
  "highlighted_resume": "<teks resume yang sama persis, tapi kata-kata yang COCOK dibungkus tag <mark class='match'>kata</mark> dan kata yang LEMAH/PERLU DIPERBAIKI dibungkus <mark class='weak'>kata</mark>>",
  "improvement_suggestions": [
    {{
      "original": "<kalimat asli dari resume yang perlu diperbaiki>",
      "improved": "<versi yang sudah diperbaiki, lebih ATS-friendly dan profesional>",
      "reason": "<alasan kenapa versi baru lebih baik>"
    }}
  ]
}}

PENTING:
- overall_score harus mencerminkan kecocokan nyata berdasarkan keyword dan kualifikasi
- matched_keywords: minimal 5 keyword yang ada di KEDUA dokumen
- missing_keywords: minimal 5 keyword penting dari lowongan yang TIDAK ada di resume
- improvement_suggestions: berikan 3-5 saran konkret
- highlighted_resume: gunakan teks resume asli, jangan dipersingkat
- Semua teks dalam Bahasa Indonesia
"""

    result = _generate_with_fallback(prompt)

    if not result["success"]:
        return {"success": False, "error": result["error"]}

    return {"success": True, "data": result["data"]}


def improve_sentence(original_sentence: str, job_context: str) -> dict:
    prompt = f"""
Kamu adalah career coach profesional. Perbaiki kalimat resume berikut agar lebih kuat, profesional, dan ATS-friendly sesuai konteks lowongan.

Kalimat asli: "{original_sentence}"
Konteks lowongan: "{job_context[:500]}"

Kembalikan HANYA JSON valid:
{{
  "improved": "<kalimat yang sudah diperbaiki, lebih kuat dan profesional>",
  "changes": "<penjelasan singkat apa yang diubah dan mengapa>"
}}
"""

    result = _generate_with_fallback(prompt)

    if not result["success"]:
        return {"success": False, "error": result["error"]}

    return {"success": True, "data": result["data"]}