from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import os
import uuid

def generate_synopsis_pdf(title: str, summary: str, key_takeaways: list, keywords: list, output_dir: str = "/tmp") -> str:
    """
    Generates a PDF report for the video synopsis.
    Returns the file path.
    """
    file_id = str(uuid.uuid4())
    file_path = os.path.join(output_dir, f"{file_id}.pdf")
    
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = styles['Heading1']
    subtitle_style = styles['Heading2']
    normal_style = styles['Normal']
    
    Story = []
    
    # Title
    Story.append(Paragraph(f"Video Synopsis: {title}", title_style))
    Story.append(Spacer(1, 12))
    
    # Summary
    Story.append(Paragraph("Summary", subtitle_style))
    Story.append(Spacer(1, 6))
    Story.append(Paragraph(summary, normal_style))
    Story.append(Spacer(1, 12))
    
    # Key Takeaways
    Story.append(Paragraph("Key Takeaways", subtitle_style))
    Story.append(Spacer(1, 6))
    bullet_points = [ListItem(Paragraph(point, normal_style)) for point in key_takeaways]
    Story.append(ListFlowable(bullet_points, bulletType='bullet'))
    Story.append(Spacer(1, 12))
    
    # Keywords
    Story.append(Paragraph("Keywords", subtitle_style))
    Story.append(Spacer(1, 6))
    keywords_str = ", ".join(keywords)
    Story.append(Paragraph(keywords_str, normal_style))
    
    # Build PDF
    doc.build(Story)
    
    return file_path
