#!/usr/bin/env python3
"""
Convert Islamic Chatbot Internship Report from Markdown to Word Document
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re

def create_word_document():
    # Read the markdown file
    with open('Islamic_Internship_Report.md', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create a new Document
    doc = Document()
    
    # Set up styles
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    
    # Process the content line by line
    lines = content.split('\n')
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Skip horizontal rules
        if line.strip() == '---':
            i += 1
            continue
        
        # Main title (# INTERNSHIP FINAL REPORT)
        if line.startswith('# ') and 'INTERNSHIP' in line:
            title = line.replace('# ', '')
            p = doc.add_paragraph()
            run = p.add_run(title)
            run.bold = True
            run.font.size = Pt(24)
            run.font.color.rgb = RGBColor(0, 51, 102)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue
        
        # Subtitle (## Islamic AI Assistant: ...)
        if line.startswith('## ') and ('Islamic' in line or 'AI' in line):
            subtitle = line.replace('## ', '')
            p = doc.add_paragraph()
            run = p.add_run(subtitle)
            run.font.size = Pt(16)
            run.font.color.rgb = RGBColor(51, 51, 51)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph()  # Add spacing
            i += 1
            continue
        
        # Document metadata (Prepared by, Company, etc.)
        if line.startswith('**') and ':' in line and '**' in line:
            doc.add_paragraph(line.replace('**', ''), style='Normal')
            i += 1
            continue
        
        # Heading 2 (## with section numbers)
        if line.startswith('## ') and re.match(r'## \d+\.', line):
            heading = line.replace('## ', '')
            p = doc.add_heading(heading, level=1)
            p.runs[0].font.color.rgb = RGBColor(0, 51, 102)
            i += 1
            continue
        
        # Heading 3 (### subsections)
        if line.startswith('### '):
            heading = line.replace('### ', '')
            p = doc.add_heading(heading, level=2)
            p.runs[0].font.color.rgb = RGBColor(51, 102, 153)
            i += 1
            continue
        
        # Heading 4 (####)
        if line.startswith('#### '):
            heading = line.replace('#### ', '').replace('**', '')
            p = doc.add_heading(heading, level=3)
            i += 1
            continue
        
        # Code blocks
        if line.strip().startswith('```'):
            # Find the end of code block
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            
            # Add code block
            code_text = '\n'.join(code_lines)
            p = doc.add_paragraph(code_text, style='Normal')
            p.runs[0].font.name = 'Consolas'
            p.runs[0].font.size = Pt(9)
            # Light gray background effect
            i += 1
            continue
        
        # Bullet lists
        if line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            # Process bold and checkmarks
            text = text.replace('**', '')
            text = text.replace('✅', '✓')
            doc.add_paragraph(text, style='List Bullet')
            i += 1
            continue
        
        # Numbered lists
        if re.match(r'^\d+\.\s+', line.strip()):
            text = re.sub(r'^\d+\.\s+', '', line.strip())
            text = text.replace('**', '')
            doc.add_paragraph(text, style='List Number')
            i += 1
            continue
        
        # Tables (simplified handling)
        if '|' in line and i+1 < len(lines) and '---' in lines[i+1]:
            # Extract table headers
            headers = [h.strip() for h in line.split('|')[1:-1]]
            
            # Skip separator line
            i += 2
            
            # Collect table rows
            table_rows = []
            while i < len(lines) and '|' in lines[i]:
                row = [cell.strip() for cell in lines[i].split('|')[1:-1]]
                table_rows.append(row)
                i += 1
            
            # Create table
            if table_rows:
                table = doc.add_table(rows=1 + len(table_rows), cols=len(headers))
                table.style = 'Light Grid Accent 1'
                
                # Add headers
                for j, header in enumerate(headers):
                    cell = table.rows[0].cells[j]
                    cell.text = header.replace('**', '')
                    cell.paragraphs[0].runs[0].bold = True
                
                # Add rows
                for row_idx, row_data in enumerate(table_rows):
                    for col_idx, cell_data in enumerate(row_data):
                        table.rows[row_idx + 1].cells[col_idx].text = cell_data.replace('**', '')
            
            continue
        
        # Regular paragraphs
        if line.strip():
            # Process bold text
            text = line
            if '**' in text:
                p = doc.add_paragraph()
                parts = text.split('**')
                for idx, part in enumerate(parts):
                    run = p.add_run(part)
                    if idx % 2 == 1:  # Odd indices are bold
                        run.bold = True
            else:
                # Handle special formatting
                text = text.replace('✅', '✓')
                doc.add_paragraph(text, style='Normal')
        else:
            # Empty line
            doc.add_paragraph()
        
        i += 1
    
    # Save the document
    output_file = 'Islamic_Chatbot_Internship_Final_Report.docx'
    doc.save(output_file)
    print(f"✅ Word document created successfully: {output_file}")
    print(f"📄 Location: {output_file}")
    return output_file

if __name__ == '__main__':
    try:
        output = create_word_document()
        print("\n🎉 Conversion complete!")
        print(f"You can now open the file: {output}")
    except Exception as e:
        print(f"❌ Error creating Word document: {e}")
        import traceback
        traceback.print_exc()
