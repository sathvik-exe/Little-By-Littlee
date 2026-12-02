p='work\\make_pdf.py'; s=open(p,encoding='utf-8-sig').read();
for a,b in {'¹':'^1','Σ':'sum','μ':'mu','ν':'nu','“':'"','”':'"','⁻':'-'}.items(): s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
