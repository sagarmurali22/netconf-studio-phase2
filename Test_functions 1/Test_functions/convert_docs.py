from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_docx():
    doc = Document()
    
    # Title
    doc.add_heading('NETCONF Studio - Quick Start Guide', 0)
    
    # Intro
    p = doc.add_paragraph('This guide will help you install and use the ')
    p.add_run('NETCONF Studio').bold = True
    p.add_run(' application.')
    
    doc.add_paragraph('---')
    
    # Section 1
    doc.add_heading('1. Installation', level=1)
    p = doc.add_paragraph()
    p.add_run('No complex setup required.').bold = True
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Locate the File').bold = True
    p.add_run(': Find the ')
    p.add_run('NETCONF Studio.exe').code = True
    p.add_run(' file (or the Installer) you received.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Launch').bold = True
    p.add_run(': Double-click the file to start the application.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('(Optional)').italic = True
    p.add_run(': You can right-click the file and choose "Send to > Desktop (create shortcut)" for easy access later.')
    
    # Note
    note_p = doc.add_paragraph()
    runner = note_p.add_run('Note: If you see a "Windows protected your PC" popup, click More info -> Run anyway. This happens because the custom application is not signed by Microsoft.')
    runner.italic = True
    
    doc.add_paragraph('---')
    
    # Section 2
    doc.add_heading('2. Configuration (First Run)', level=1)
    doc.add_paragraph('Before running tests, you must configure the connection to your test device (DUT).')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Click ')
    p.add_run('Settings').bold = True
    p.add_run(' in the left sidebar.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Enter your device details:')
    
    # Sub-bullets
    doc.add_paragraph('Host: IP address of the NETCONF server (e.g., 192.168.1.10).', style='List Bullet')
    doc.add_paragraph('Port: Usually 830.', style='List Bullet')
    doc.add_paragraph('Username / Password: SSH Login credentials.', style='List Bullet')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Click ')
    p.add_run('Save Connection Settings').bold = True
    p.add_run('.')
    
    # Image 1
    img_path = 'docs/images/settings.png'
    if os.path.exists(img_path):
        doc.add_picture(img_path, width=Inches(5.0))
        last_paragraph = doc.paragraphs[-1] 
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph('---')
    
    # Section 3
    doc.add_heading('3. Running Test Suites', level=1)
    doc.add_paragraph('Once connected, you can verify your device NACM implementation.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Click ')
    p.add_run('Run Tests').bold = True
    p.add_run(' in the sidebar.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Select your ')
    p.add_run('Customer Suite').bold = True
    p.add_run(' (e.g., "AT&T") from the dropdown.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Click the Green ')
    p.add_run('Run Tests').bold = True
    p.add_run(' button.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('Watch the ')
    p.add_run('Console').bold = True
    p.add_run(' for live progress.')
    
    p = doc.add_paragraph(style='List Number')
    p.add_run('When finished, click ')
    p.add_run('Open Report').bold = True
    p.add_run(' to view the HTML results.')
    
    # Image 2
    img_path = 'docs/images/run_tests.png'
    if os.path.exists(img_path):
        doc.add_picture(img_path, width=Inches(6.0))
        last_paragraph = doc.paragraphs[-1] 
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
    doc.add_paragraph('---')
    
    # Section 4
    doc.add_heading('4. Troubleshooting', level=1)
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run('Connection Failed?').bold = True
    p.add_run(' Check that your PC can ping the Host IP and that Port 830 is open.')
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run('Missing Features?').bold = True
    p.add_run(' Ensure you are running the latest version of the .exe.')

    doc.save('NETCONF_Studio_Installation_Guide.docx')
    print("Created NETCONF_Studio_Installation_Guide.docx")

if __name__ == "__main__":
    create_docx()
