from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from xhtml2pdf import pisa
from jinja2 import Template

app = FastAPI()

class LineItem(BaseModel):
    description: str
    quantity: int
    rate: float

class InvoiceRequest(BaseModel):
    invoice_number: str
    date: str
    due_date: str
    payment_terms: str
    po_number: str
    from_company: str
    bill_to: str
    items: List[LineItem]
    tax_rate: Optional[float] = 0.0
    discount: Optional[float] = 0.0
    notes: Optional[str] = ""
    terms: Optional[str] = ""

def convert_html_to_pdf(source_html, output_filename):
    with open(output_filename, "w+b") as result_file:
        pisa_status = pisa.CreatePDF(source_html, dest=result_file)
    return pisa_status.err

@app.post("/generate-pdf")
async def generate_pdf(data: InvoiceRequest):
    # Calculate all financial totals
    subtotal = sum(item.quantity * item.rate for item in data.items)
    tax_amount = subtotal * (data.tax_rate / 100)
    total = (subtotal + tax_amount) - data.discount

    # Load and render the HTML template
    with open("template.html", "r") as file:
        template_str = file.read()

    jinja_template = Template(template_str)
    html_content = jinja_template.render(
        data=data,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total=total
    )

    # Convert to PDF and return
    output_filename = "output.pdf"
    convert_html_to_pdf(html_content, output_filename)
    return FileResponse(output_filename, media_type="application/pdf", filename=f"invoice_{data.invoice_number}.pdf")
