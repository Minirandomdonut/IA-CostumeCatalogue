from fpdf import FPDF
from pricing_module import number_text

class ExportModule:
    def __init__(self, catalogue):
        self._catalogue = catalogue

    def export_pdf(self, category, path):
        products = self._catalogue.get_category(category)
        if not products:
            return 0
        if path == "":
            return 0
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=16)
        pdf.cell(0, 12, f"Price list: {category}")
        pdf.ln()
        pdf.set_font("Helvetica", style="B", size=12)
        self._write_row(pdf, "Product", "Wholesale", "Retail")
        pdf.set_font("Helvetica", size=12)
        for product in products:
            self._write_row(pdf, product.name(), number_text(product.wholesale()), number_text(product.retail()))
        pdf.output(path)
        count = len(products)
        return count

    def _write_row(self, pdf, name, wholesale, retail):
        name = name.encode("latin-1", "replace").decode("latin-1")
        pdf.cell(130, 8, name, border=1)
        pdf.cell(30, 8, wholesale, border=1)
        pdf.cell(30, 8, retail, border=1)
        pdf.ln()