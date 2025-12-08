import re
import sys
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def markdown_to_docx(md_file, docx_file):
    document = Document()
    
    # Simple style adjustments
    style = document.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    with open(md_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_code_block = False
    code_content = []

    for line in lines:
        stripped = line.strip()
        
        # Code Blocks
        if stripped.startswith("```"):
            if in_code_block:
                # End of block
                p = document.add_paragraph()
                p.style = 'Quote' # Use Quote style for code looks
                runner = p.add_run("\n".join(code_content))
                runner.font.name = 'Courier New'
                runner.font.size = Pt(9)
                code_content = []
                in_code_block = False
            else:
                in_code_block = True
            continue
            
        if in_code_block:
            code_content.append(line.rstrip())
            continue

        # Headers
        if stripped.startswith('# '):
            document.add_heading(stripped[2:], level=1)
        elif stripped.startswith('## '):
            document.add_heading(stripped[3:], level=2)
        elif stripped.startswith('### '):
            document.add_heading(stripped[4:], level=3)
        
        # Lists
        elif stripped.startswith('* ') or stripped.startswith('- '):
            document.add_paragraph(stripped[2:], style='List Bullet')
        elif stripped and stripped[0].isdigit() and stripped[1] == '.':
             # Naive ordered list
             document.add_paragraph(stripped[2:].strip(), style='List Number')
             
        # Tables (Naive) - just write as text for now or skip complex parsing
        elif stripped.startswith('|'):
            p = document.add_paragraph()
            runner = p.add_run(stripped)
            runner.font.name = 'Courier New'
            runner.font.size = Pt(8)
            
        # Normal Text
        elif stripped:
            # Handle Bold/Italic simple regex
            p = document.add_paragraph()
            
            # Simple bold ** processing - very naive
            parts = re.split(r'(\*\*.*?\*\*)', stripped)
            for part in parts:
                if part.startswith('**') and part.endswith('**'):
                    run = p.add_run(part[2:-2])
                    run.bold = True
                else:
                    p.add_run(part)
        
        # Empty lines - ignore or add spacing? 
        # docx adds spacing by default for paragraphs

    document.save(docx_file)
    print(f"Generated {docx_file}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python convert_docs.py <input.md> <output.docx>")
    else:
        markdown_to_docx(sys.argv[1], sys.argv[2])
