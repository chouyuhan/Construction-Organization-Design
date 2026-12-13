# -*- coding: utf-8 -*-
"""把 deliverables/*.docx 转成 PDF（用本机 Word COM，失败则回退 LibreOffice）。"""
import os, subprocess, sys, glob

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def word_convert(docx_path, pdf_path):
    try:
        import win32com.client as win32
    except Exception:
        return False
    try:
        word = win32.Dispatch('Word.Application')
        word.Visible = False
        doc = word.Documents.Open(docx_path, ReadOnly=True)
        doc.SaveAs(pdf_path, FileFormat=17)
        doc.Close(False)
        word.Quit()
        return True
    except Exception as e:
        print('Word COM 失败：', e)
        return False

def soffice_convert(docx_path, outdir):
    for exe in ('soffice', 'soffice.exe',
                r'C:\Program Files\LibreOffice\program\soffice.exe',
                r'C:\Program Files (x86)\LibreOffice\program\soffice.exe'):
        try:
            subprocess.run([exe, '--headless', '--convert-to', 'pdf', '--outdir', outdir, docx_path],
                           check=True, timeout=300)
            return True
        except Exception:
            continue
    return False

def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'deliverables', '*.docx')))
    if not files:
        print('没有找到 docx')
        return 1
    for f in files:
        pdf = os.path.splitext(f)[0] + '.pdf'
        if os.path.exists(pdf) and os.path.getmtime(pdf) > os.path.getmtime(f):
            print('跳过（已最新）：', pdf)
            continue
        ok = word_convert(f, pdf) or soffice_convert(f, os.path.dirname(f))
        print(('OK  ' if ok else 'FAIL') + '  ' + os.path.basename(f))
    return 0

if __name__ == '__main__':
    sys.exit(main())
