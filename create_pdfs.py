from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def create_pdf(input_file, output_file):

    pdf = canvas.Canvas(output_file, pagesize=A4)

    width, height = A4
    y_position = height - 50

    with open(input_file, "r", encoding="utf-8") as file:

        for line in file:

            if y_position < 50:

                pdf.showPage()
                y_position = height - 50

            pdf.drawString(50, y_position, line.strip())
            y_position -= 25

    pdf.save()

    print(output_file, "created successfully!")


create_pdf("policy_a.txt", "policy_a.pdf")
create_pdf("policy_b.txt", "policy_b.pdf")