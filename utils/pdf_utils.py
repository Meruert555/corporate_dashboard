from fpdf import FPDF
import os

class HRPDF(FPDF):
    def __init__(self):
        super().__init__()
        # Шрифт жолы
        font_dir = os.path.join(os.path.dirname(__file__), '..', 'static', 'fonts')
        font_path = os.path.join(font_dir, 'DejaVuSans.ttf')
        
        if os.path.exists(font_path):
            self.add_font('DejaVu', '', font_path)
            self.font_available = True
        else:
            print(f"ҚАТЕ: DejaVu шрифті табылмады! Жол: {font_path}")
            print("PDF-те кириллица шықпайды. Шрифтті static/fonts/DejaVuSans.ttf жолына орналастырыңыз.")
            self.font_available = False

    def header(self):
        if self.font_available:
            self.set_font('DejaVu', '', 16)
        else:
            # ASCII ғана
            self.set_font('Helvetica', 'B', 16)
        self.set_text_color(44, 62, 80)
        # Кириллица болмаса, қазақша сөздерді ASCII-ге ауыстырамыз
        title = 'CORPORATE DASHBOARD - Resmi anyqtama' if not self.font_available else 'CORPORATE DASHBOARD - Ресми анықтама'
        self.cell(0, 10, title, align='C', border=False)
        self.ln(15)

    def footer(self):
        self.set_y(-20)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128)
        self.cell(0, 10, f'Bet {self.page_no()}/{{nb}}', align='C')


def generate_certificate_pdf(user_name, cert_type, cert_date, qr_path, output_path):
    type_names = {
        'WORK': 'Jumys ornynan anyqtama',
        'SALARY': 'Jalaqy turaly anyqtama',
        'VACATION': 'Enbek demalysy turaly anyqtama'
    }
    if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'static', 'fonts', 'DejaVuSans.ttf')):
        type_names = {
            'WORK': 'Жұмыс орнынан анықтама',
            'SALARY': 'Жалақы туралы анықтама',
            'VACATION': 'Еңбек демалысы туралы анықтама'
        }

    pdf = HRPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=25)

    font_name = 'DejaVu' if pdf.font_available else 'Helvetica'

    # Тақырып
    pdf.set_font(font_name, '', 14)
    pdf.cell(0, 10, type_names.get(cert_type, 'Anyqtama'), align='C')
    pdf.ln(10)

    # Мәтін
    pdf.set_font(font_name, '', 12)
    if pdf.font_available:
        text = (f"Осы анықтама {user_name} есіміне берілді.\n"
                f"Күні: {cert_date}\n"
                f"Түрі: {type_names.get(cert_type, '')}\n\n"
                f"Бұл құжат автоматты түрде қалыптастырылды және төмендегі QR код арқылы расталады.")
    else:
        text = (f"Osy anyqtama {user_name} esіmіne berіldі.\n"
                f"Kuni: {cert_date}\n"
                f"Turi: {type_names.get(cert_type, '')}\n\n"
                f"Bul qujat avtomatty turde qalyptastyryldy jane tomendegi QR kod arqyly rastalady.")
    pdf.multi_cell(0, 8, text)
    pdf.ln(10)

    # QR код
    if qr_path and os.path.exists(qr_path):
        try:
            pdf.image(qr_path, x=pdf.w / 2 - 25, w=50)
        except Exception as e:
            pdf.set_text_color(255, 0, 0)
            pdf.cell(0, 10, f"QR suretin qosu mumkin bolmady: {e}", align='C')

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    return output_path