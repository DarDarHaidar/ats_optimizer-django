from django import forms


class ResumeAnalyzerForm(forms.Form):
    resume_pdf = forms.FileField(
        label='Upload Resume (PDF)',
        help_text='Format PDF, maksimal 5MB',
        widget=forms.FileInput(attrs={
            'accept': '.pdf',
            'class': 'file-input'
        })
    )
    job_description = forms.CharField(
        label='Deskripsi Lowongan Kerja',
        help_text='Paste teks lengkap dari lowongan kerja impianmu',
        widget=forms.Textarea(attrs={
            'rows': 10,
            'placeholder': 'Contoh:\n\nPosisi: Backend Developer\n\nKualifikasi:\n- Pengalaman 2+ tahun dengan Python\n- Familiar dengan Django/FastAPI\n- Menguasai SQL dan database management\n...',
            'class': 'job-textarea'
        })
    )
    
    def clean_resume_pdf(self):
        file = self.cleaned_data.get('resume_pdf')
        if file:
            if not file.name.endswith('.pdf'):
                raise forms.ValidationError('Hanya file PDF yang diterima.')
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Ukuran file maksimal 5MB.')
        return file