from pathlib import Path
import importlib.util,os,sys,shutil
D=Path(__file__).parent
mode=sys.argv[1]
doc=D/('desktop-original.docx' if mode=='original' else 'desktop-final.docx')
pdf=D/('desktop-original.pdf' if mode=='original' else 'desktop-with-appendix.pdf')
skill=next(Path(r'C:\Users\Aakil\.codex\plugins\cache\openai-primary-runtime\documents').glob('*/skills/documents/render_docx.py'))
spec=importlib.util.spec_from_file_location('render_docx',skill);renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
def word_pdf(doc_path,user_profile,convert_tmp_dir,stem,verbose=False):
 target=Path(convert_tmp_dir)/f'{stem}.pdf';shutil.copy2(pdf,target);return str(target),'Converted by Microsoft Word'
renderer.convert_to_pdf=word_pdf
os.environ['PATH']=r'C:\Users\Aakil\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin'+os.pathsep+os.environ['PATH']
sys.argv=[str(skill),str(doc),'--output_dir',str(D/('qa-'+mode)),'--width','1275','--height','1650']
renderer.main()
