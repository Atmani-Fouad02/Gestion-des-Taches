from typing import List
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from models.task import Task

class ExportManager:
    @staticmethod
    def export_to_pdf(tasks: List[Task], filename: str = "tasks_report.pdf") -> bool:
        """Exporte les tâches vers un fichier PDF"""
        try:
            # Créer le document PDF
            doc = SimpleDocTemplate(filename, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            # Titre
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30
            )
            elements.append(Paragraph("Rapport des Tâches", title_style))
            
            # Date du rapport
            date_style = ParagraphStyle(
                'CustomDate',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.gray
            )
            elements.append(Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y %H:%M')}", date_style))
            elements.append(Spacer(1, 20))
            
            # Tableau des tâches
            table_data = [['Nom', 'Description', 'Date d\'échéance', 'Priorité', 'Catégorie']]
            
            for task in tasks:
                table_data.append([
                    task.name,
                    task.description,
                    task.due_date.strftime('%d/%m/%Y'),
                    task.priority.value,
                    task.category
                ])
            
            # Créer le tableau
            table = Table(table_data, colWidths=[100, 150, 100, 80, 100])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 12),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            # Générer le PDF
            doc.build(elements)
            return True
            
        except Exception as e:
            print(f"Erreur lors de l'exportation PDF: {e}")
            return False 