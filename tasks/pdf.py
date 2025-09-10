from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def render_tasks_pdf(tasks_queryset) -> bytes:
	buffer = BytesIO()
	p = canvas.Canvas(buffer, pagesize=A4)
	width, height = A4
	x_margin = 40
	y = height - 40
	p.setFont("Helvetica-Bold", 14)
	p.drawString(x_margin, y, "Tasks Export")
	y -= 24
	p.setFont("Helvetica", 10)
	for task in tasks_queryset.select_related("category"):
		if y < 60:
			p.showPage()
			y = height - 40
		p.drawString(x_margin, y, f"[{ 'x' if task.is_completed else ' ' }] {task.title} (P{task.priority})")
		y -= 14
		if task.description:
			p.setFont("Helvetica-Oblique", 9)
			for line in task.description.splitlines()[:3]:
				p.drawString(x_margin + 16, y, line[:100])
				y -= 12
			p.setFont("Helvetica", 10)
		if task.category:
			p.drawString(x_margin + 16, y, f"Category: {task.category.name}")
			y -= 12
	p.showPage()
	p.save()
	pdf = buffer.getvalue()
	buffer.close()
	return pdf

