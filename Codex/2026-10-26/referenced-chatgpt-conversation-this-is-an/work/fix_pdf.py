p=r'work\\make_pdf.py'
s=open(p,encoding='utf-8-sig').read()
rep={'λ':'lambda','∂':'subdiff','ᵢ':'i','₁':'1','₂':'2','ᵀ':'^T','∇':'grad','ρ':'rho','α':'alpha','≥':'>=','≤':'<=','−':'-','–':'-','×':' x ','½':'1/2','∈':'in','||':'|','²':'^2','*':'*','ₙ':'n','ᵏ':'k'}
for a,b in rep.items(): s=s.replace(a,b)
# normalize a few words where ASCII notation reads more clearly
s=s.replace('strictly positive simplex','strictly positive simplex')
open(p,'w',encoding='utf-8').write(s)
