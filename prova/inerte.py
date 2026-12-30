"""Liston kontrollet e kabinës që vetëm lëvizin: variabla e tyre nuk lexohet nga asnjë sistem, ekran, dritë ose zë."""
import re,json,glob,os,collections
os.chdir(os.path.expanduser('~/Projects/b744-msfs24')); S='projekti/PackageSources/'
x=open(S+'SimObjects/Airplanes/FossWings_B744/model/B744_Interior.xml').read().replace('&gt;','>').replace('&lt;','<')
W='/mnt/ssd2/SteamLibrary/steamapps/common/MSFS2024/Packages/workingtitle-instruments-b747-8i/html_ui/'
js=''.join(open(f,errors='replace').read() for f in glob.glob(S+'html_ui/**/*.js',recursive=True)+glob.glob(W+'**/*.js',recursive=True)+glob.glob(S+'SimObjects/**/*.xml',recursive=True) if 'B744_Interior.xml' not in f)
C=json.load(open('skripte/int.json'))['clicks']; comp=dict(re.findall(r'<Component ID="([^"]*)"[^>]*>(.*?)</Component>',x,re.S))
lex=collections.defaultdict(set)   # variabla -> komponentët jo-klikim e jo-animacion që e lexojnë
for n,b in comp.items():
    if n.startswith(('CLK_','A_')): continue
    for v in re.findall(r'\(L:(B744_\w+)',b): lex[v].add(n)
grup=collections.defaultdict(list)
for n,m in C:
    b=comp.get(n,''); w=[v for v in re.findall(r'>L:(B744_\w+)\)',b) if v!='B744_CLK']
    if not b: grup['PA SJELLJE'].append(n); continue
    if re.search(r'>[HKB]:|>A:|>L:(?!B744)',b): continue
    if any(lex.get(v) or re.search(r'\b'+v+r'\b',js) for v in w): continue
    a=' '.join(map(str,m['args'])); d=[t for t in a.split() if '/' in t]; grup[re.sub(r'_(up|dn|down|\d+)$','',(d[0] if d else a).replace('laminar/B747/',''))].append(n+':'+','.join(w)[:60])
LEX=re.compile(r'button_switch_position_(3[45]|2[6-9]|4[67]|8[456])$|air_.*rheostat|pack_ctrl_sel|clock_(et|set)_sel')   # lexohen në JS me emër të ndërtuar
for k in list(grup): grup[k]=[z for z in grup[k] if not LEX.search(z.split(':')[-1].split(',')[0])]
grup={k:v for k,v in grup.items() if v}
if __name__=='__main__':
    print(sum(map(len,grup.values())),'inerte')
    for k in sorted(grup): print(k,'|',' '.join(grup[k]))
