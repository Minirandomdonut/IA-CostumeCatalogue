from fpdf import FPDF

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
            self._write_row(pdf, product.name(), f"{product.wholesale():.0f}", f"{product.retail():.0f}")
        pdf.output(path)
        count = len(products)
        return count

    def _write_row(self, pdf, name, wholesale, retail):
        pdf.cell(110, 8, name, border=1)
        pdf.cell(40, 8, wholesale, border=1)
        pdf.cell(40, 8, retail, border=1)
        pdf.ln()
