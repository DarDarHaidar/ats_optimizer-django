from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json

from .forms import ResumeAnalyzerForm
from .utils.pdf_reader import extract_text_from_pdf
from .utils.ai_analyzer import analyze_resume_vs_job, improve_sentence


def index(request):
    """Halaman utama dengan form upload."""
    form = ResumeAnalyzerForm()
    return render(request, 'analyzer/index.html', {'form': form})


def analyze(request):
    """Proses analisis resume vs lowongan."""
    if request.method != 'POST':
        return render(request, 'analyzer/index.html', {'form': ResumeAnalyzerForm()})
    
    form = ResumeAnalyzerForm(request.POST, request.FILES)
    
    if not form.is_valid():
        return render(request, 'analyzer/index.html', {
            'form': form,
            'error': 'Form tidak valid. Periksa kembali input Anda.'
        })
    
    # Baca PDF
    pdf_file = request.FILES['resume_pdf']
    resume_text, pdf_error = extract_text_from_pdf(pdf_file)
    
    if pdf_error:
        return render(request, 'analyzer/index.html', {
            'form': form,
            'error': pdf_error
        })
    
    job_description = form.cleaned_data['job_description']
    
    # Analisis dengan AI
    result = analyze_resume_vs_job(resume_text, job_description)
    
    if not result['success']:
        return render(request, 'analyzer/index.html', {
            'form': form,
            'error': result['error']
        })
    
    data = result['data']
    
    # Simpan job_description di session untuk fitur "Improve"
    request.session['job_description'] = job_description[:1000]
    
    return render(request, 'analyzer/result.html', {
        'data': data,
        'resume_filename': pdf_file.name,
    })


@require_POST
def improve_text(request):
    """AJAX endpoint: perbaiki satu kalimat dengan AI."""
    try:
        body = json.loads(request.body)
        original = body.get('original', '').strip()
        job_context = request.session.get('job_description', '')
        
        if not original:
            return JsonResponse({'success': False, 'error': 'Teks tidak boleh kosong.'})
        
        result = improve_sentence(original, job_context)
        return JsonResponse(result)
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})