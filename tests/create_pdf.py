from reportlab.pdfgen import canvas

def create_pdf(filename):
    c = canvas.Canvas(filename)
    c.drawString(100, 750, "This is a test PDF document for KnoChat.")
    c.drawString(100, 730, "It contains some sample text to verify the RAG pipeline.")
    c.drawString(100, 710, "The quick brown fox jumps over the lazy dog.")
    c.drawString(100, 690, "End of document.")
    c.save()

if __name__ == "__main__":
    create_pdf("test_doc.pdf")
    print("Created test_doc.pdf")
