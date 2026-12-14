import json, os, sys, uuid, shutil, subprocess
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP='The Biggest PC'
DATA=os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'TheBiggestPC')
DB=os.path.join(DATA,'career.json')

def fresh(): return {'player':'', 'club':'', 'competition':'', 'season':'', 'round':'', 'matches':[], 'journal':[]}

class App(tk.Tk):
 def __init__(self):
  super().__init__(); self.title('The Biggest — PC companion'); self.geometry('1040x720'); self.minsize(850,600); self.configure(bg='#10161d')
  os.makedirs(DATA,exist_ok=True); self.data=self.load(); self.style=ttk.Style(self); self.style.theme_use('clam'); self.style.configure('.',background='#18222c',foreground='#eaf0f4',fieldbackground='#10161d'); self.style.configure('TNotebook',background='#10161d'); self.style.configure('TNotebook.Tab',padding=(18,9)); self.style.configure('TButton',padding=7); self.style.configure('Treeview',background='#111922',fieldbackground='#111922',rowheight=26); self.style.configure('Treeview.Heading',background='#263541')
  top=tk.Frame(self,bg='#121c25',height=70); top.pack(fill='x'); tk.Label(top,text='THE BIGGEST',font=('Segoe UI',20,'bold'),fg='#f1bd4b',bg='#121c25').pack(side='left',padx=22,pady=14); tk.Label(top,text='PC COMPANION  •  LOCAL SAVE',font=('Segoe UI',10),fg='#9fb0bc',bg='#121c25').pack(side='left')
  self.nb=ttk.Notebook(self); self.nb.pack(fill='both',expand=True,padx=16,pady=14)
  self.career=ttk.Frame(self.nb,padding=16); self.games=ttk.Frame(self.nb,padding=16); self.journal=ttk.Frame(self.nb,padding=16); self.settings=ttk.Frame(self.nb,padding=16)
  for frame,name in [(self.career,'Carreira'),(self.games,'Partidas'),(self.journal,'Jornal'),(self.settings,'Dados / ajuda')]: self.nb.add(frame,text=name)
  self.build_career(); self.build_games(); self.build_journal(); self.build_settings(); self.refresh()
 def load(self):
  try:
   with open(DB,encoding='utf-8') as f: d=json.load(f)
   return {**fresh(),**d}
  except: return fresh()
 def save(self):
  os.makedirs(DATA,exist_ok=True); tmp=DB+'.tmp'
  with open(tmp,'w',encoding='utf-8') as f: json.dump(self.data,f,ensure_ascii=False,indent=2)
  os.replace(tmp,DB)
 def entry(self,parent,label,key):
  row=ttk.Frame(parent); row.pack(fill='x',pady=5); ttk.Label(row,text=label,width=20).pack(side='left'); v=tk.StringVar(value=self.data.get(key,'')); e=ttk.Entry(row,textvariable=v);e.pack(side='left',fill='x',expand=True); setattr(self,'v_'+key,v)
 def build_career(self):
  ttk.Label(self.career,text='Perfil da carreira',font=('Segoe UI',18,'bold')).pack(anchor='w',pady=(0,12))
  for label,key in [('Jogador','player'),('Clube','club'),('Competição','competition'),('Temporada','season'),('Rodada atual','round')]: self.entry(self.career,label,key)
  ttk.Button(self.career,text='Salvar perfil',command=self.save_profile).pack(anchor='e',pady=12)
  ttk.Separator(self.career).pack(fill='x',pady=12); ttk.Label(self.career,text='Resumo',font=('Segoe UI',14,'bold')).pack(anchor='w'); self.summary=ttk.Label(self.career,text='',justify='left');self.summary.pack(anchor='w',pady=10)
  ttk.Label(self.career,text='Independent desktop companion. Enter and correct career information manually; it does not read PES live.',wraplength=850).pack(anchor='w',side='bottom',pady=12)
 def save_profile(self):
  for k in ('player','club','competition','season','round'): self.data[k]=getattr(self,'v_'+k).get().strip()
  self.save(); self.refresh(); messagebox.showinfo('Salvo','Perfil atualizado neste PC.')
 def build_games(self):
  ttk.Label(self.games,text='Registrar resultado e estatísticas',font=('Segoe UI',18,'bold')).pack(anchor='w',pady=(0,10))
  form=ttk.Frame(self.games);form.pack(fill='x')
  self.vars={}
  labels=[('Data','date'),('Adversário','opponent'),('Placar do seu time','score_for'),('Placar rival','score_against'),('Gols','goals'),('Assistências','assists'),('Finalizações','shots'),('Nota','rating'),('Observações','notes')]
  for i,(lab,key) in enumerate(labels):
   r,c=divmod(i,2); ttk.Label(form,text=lab).grid(row=r,column=c*2,sticky='w',padx=(0,8),pady=6); sv=tk.StringVar(value=datetime.now().strftime('%d/%m/%Y') if key=='date' else '');ttk.Entry(form,textvariable=sv,width=32).grid(row=r,column=c*2+1,sticky='ew',padx=(0,18),pady=6);self.vars[key]=sv
  form.columnconfigure(1,weight=1);form.columnconfigure(3,weight=1)
  btns=ttk.Frame(self.games);btns.pack(fill='x',pady=10);ttk.Button(btns,text='Salvar partida',command=self.add_match).pack(side='left');ttk.Button(btns,text='Importar imagem (OCR opcional)',command=self.ocr).pack(side='left',padx=8)
  self.matchtree=ttk.Treeview(self.games,columns=('date','opponent','score','stats'),show='headings',height=11); 
  for col,title,w in [('date','Data',100),('opponent','Adversário',200),('score','Placar',120),('stats','Gols / Assist. / Chutes / Nota',300)]:self.matchtree.heading(col,text=title);self.matchtree.column(col,width=w)
  self.matchtree.pack(fill='both',expand=True); ttk.Button(self.games,text='Excluir partida selecionada',command=self.delete_match).pack(anchor='e',pady=8)
 def add_match(self):
  g={k:v.get().strip() for k,v in self.vars.items()};g.update(id=str(uuid.uuid4()),competition=self.data.get('competition',''),season=self.data.get('season',''),round=self.data.get('round',''))
  if not g['opponent']: messagebox.showwarning('Falta informação','Preencha pelo menos o adversário.');return
  self.data['matches'].append(g);self.save();self.refresh();
  for k,v in self.vars.items():
   if k not in ('date',):v.set('')
 def delete_match(self):
  sel=self.matchtree.selection()
  if not sel:return
  idx=int(sel[0]); del self.data['matches'][idx];self.save();self.refresh()
 def ocr(self):
  p=filedialog.askopenfilename(title='Escolha uma captura de tela',filetypes=[('Imagens','*.png *.jpg *.jpeg *.bmp'),('Todos','*.*')])
  if not p:return
  exe=shutil.which('tesseract')
  if not exe:
   messagebox.showinfo('OCR não instalado','Imagem selecionada, mas OCR automático não está disponível neste pacote. Digite os dados manualmente. Nenhuma leitura foi simulada.');return
  try:
   out=subprocess.run([exe,p,'stdout','-l','por+eng'],capture_output=True,text=True,timeout=30).stdout
   messagebox.showinfo('Texto reconhecido — confira antes de salvar',out[:5000] or 'Nenhum texto encontrado.');
  except Exception as e: messagebox.showerror('OCR falhou',str(e))
 def build_journal(self):
  ttk.Label(self.journal,text='Jornal da carreira',font=('Segoe UI',18,'bold')).pack(anchor='w',pady=(0,10)); f=ttk.Frame(self.journal);f.pack(fill='x')
  ttk.Label(f,text='Título').grid(row=0,column=0,sticky='w');self.jtitle=tk.StringVar();ttk.Entry(f,textvariable=self.jtitle).grid(row=0,column=1,sticky='ew',padx=8,pady=4)
  ttk.Label(f,text='Edição / data').grid(row=1,column=0,sticky='w');self.jdate=tk.StringVar(value=datetime.now().strftime('%d/%m/%Y'));ttk.Entry(f,textvariable=self.jdate).grid(row=1,column=1,sticky='ew',padx=8,pady=4)
  ttk.Label(f,text='Texto').grid(row=2,column=0,sticky='nw');self.jtext=tk.Text(f,height=6,wrap='word',bg='#10161d',fg='#eaf0f4',insertbackground='white');self.jtext.grid(row=2,column=1,sticky='ew',padx=8,pady=4);f.columnconfigure(1,weight=1)
  ttk.Button(f,text='Criar edição',command=self.add_journal).grid(row=3,column=1,sticky='e',pady=7)
  self.jtree=ttk.Treeview(self.journal,columns=('date','title'),show='headings',height=9);self.jtree.heading('date',text='Edição/data');self.jtree.heading('title',text='Título');self.jtree.column('date',width=130);self.jtree.column('title',width=600);self.jtree.pack(fill='both',expand=True,pady=6)
  row=ttk.Frame(self.journal);row.pack(fill='x');ttk.Button(row,text='Abrir / editar selecionada',command=self.edit_journal).pack(side='left');ttk.Button(row,text='Excluir selecionada',command=self.delete_journal).pack(side='left',padx=8)
 def add_journal(self):
  if not self.jtitle.get().strip(): messagebox.showwarning('Falta título','Informe o título da edição.');return
  self.data['journal'].append({'id':str(uuid.uuid4()),'date':self.jdate.get(),'title':self.jtitle.get().strip(),'text':self.jtext.get('1.0','end').strip()});self.save();self.refresh();self.jtitle.set('');self.jtext.delete('1.0','end')
 def edit_journal(self):
  sel=self.jtree.selection()
  if not sel:return
  idx=int(sel[0]);j=self.data['journal'][idx]; win=tk.Toplevel(self);win.title('Revisar edição');win.geometry('650x420'); ttk.Label(win,text='Título').pack(anchor='w',padx=12,pady=(12,3));title=ttk.Entry(win);title.pack(fill='x',padx=12);title.insert(0,j['title']); ttk.Label(win,text='Texto').pack(anchor='w',padx=12,pady=(12,3));txt=tk.Text(win,wrap='word',bg='#10161d',fg='#eaf0f4',insertbackground='white');txt.pack(fill='both',expand=True,padx=12);txt.insert('1.0',j['text'])
  def save_edit():j['title']=title.get();j['text']=txt.get('1.0','end').strip();self.save();self.refresh();win.destroy()
  ttk.Button(win,text='Salvar revisão',command=save_edit).pack(anchor='e',padx=12,pady=10)
 def delete_journal(self):
  sel=self.jtree.selection()
  if sel and messagebox.askyesno('Excluir','Excluir esta edição?'):del self.data['journal'][int(sel[0])];self.save();self.refresh()
 def build_settings(self):
  ttk.Label(self.settings,text='Dados locais e privacidade',font=('Segoe UI',18,'bold')).pack(anchor='w',pady=(0,10));ttk.Label(self.settings,text=f'O arquivo de carreira fica neste computador: {DB}',wraplength=900).pack(anchor='w',pady=6)
  row=ttk.Frame(self.settings);row.pack(anchor='w',pady=12);ttk.Button(row,text='Exportar JSON…',command=self.export).pack(side='left');ttk.Button(row,text='Importar JSON…',command=self.import_json).pack(side='left',padx=8)
  ttk.Separator(self.settings).pack(fill='x',pady=16);ttk.Label(self.settings,text='Compatibilidade: Windows 10/11, 64 bits. O aplicativo é local e funciona offline depois de baixado. Não precisa de login nem altera o PES ou o APK Android.',wraplength=900).pack(anchor='w');ttk.Label(self.settings,text='A leitura ao vivo do jogo / sobreposição Android não está disponível no PC. Imagem pode ser escolhida para OCR somente se Tesseract estiver instalado; caso contrário, preencha e corrija manualmente.',wraplength=900).pack(anchor='w',pady=10)
 def export(self):
  p=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')],initialfile='the-biggest-carreira.json')
  if p:
   with open(p,'w',encoding='utf-8') as f:json.dump(self.data,f,ensure_ascii=False,indent=2)
 def import_json(self):
  p=filedialog.askopenfilename(filetypes=[('JSON','*.json')])
  if not p:return
  try:
   d=json.load(open(p,encoding='utf-8'))
   if not isinstance(d,dict):raise ValueError('Formato inválido')
   self.data={**fresh(),**d};self.save();self.refresh();messagebox.showinfo('Importado','Dados substituídos com o conteúdo do JSON selecionado.')
  except Exception as e:messagebox.showerror('Importação falhou',str(e))
 def refresh(self):
  if hasattr(self,'summary'):self.summary.configure(text=f"Jogador: {self.data.get('player') or '—'}   |   Clube: {self.data.get('club') or '—'}\nCompetição: {self.data.get('competition') or '—'}   |   Temporada: {self.data.get('season') or '—'}   |   Rodada: {self.data.get('round') or '—'}\nPartidas registradas: {len(self.data['matches'])}   |   Edições do jornal: {len(self.data['journal'])}")
  if hasattr(self,'matchtree'):
   for i in self.matchtree.get_children():self.matchtree.delete(i)
   for i,g in enumerate(self.data['matches']):self.matchtree.insert('', 'end',iid=str(i),values=(g.get('date'),g.get('opponent'),f"{g.get('score_for','')}–{g.get('score_against','')}",f"{g.get('goals','')} / {g.get('assists','')} / {g.get('shots','')} / {g.get('rating','')}"))
  if hasattr(self,'jtree'):
   for i in self.jtree.get_children():self.jtree.delete(i)
   for i,j in enumerate(self.data['journal']):self.jtree.insert('', 'end',iid=str(i),values=(j.get('date'),j.get('title')))
if __name__=='__main__': App().mainloop()
