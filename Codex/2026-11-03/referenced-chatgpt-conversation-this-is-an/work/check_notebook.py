import json
from pathlib import Path
p=Path('outputs/UCI_Seeds_KMeans_From_Scratch.ipynb')
nb=json.loads(p.read_text(encoding='utf-8-sig'))
assert nb['nbformat']==4 and len(nb['cells']) >= 10
code_cells=[c for c in nb['cells'] if c['cell_type']=='code']
for i,c in enumerate(code_cells,1): compile(''.join(c['source']),f'code-cell-{i}','exec')
ns={'np': __import__('numpy'), 'X_scaled': __import__('numpy').vstack([__import__('numpy').random.default_rng(7).normal(loc,0.15,(40,3)) for loc in ([0,0,0],[4,4,4],[-4,4,-3])])}
# Exercise the complete from-scratch algorithm cell independently using synthetic data.
source=''.join(code_cells[3]['source'])
exec(source,ns)
import numpy as np
rng=np.random.default_rng(7)
X=np.vstack([rng.normal(loc,0.15,(40,3)) for loc in ([0,0,0],[4,4,4],[-4,4,-3])])
labels,centers,n_iter=ns['kmeans_from_scratch'](X,k=3,random_state=42)
counts=np.bincount(labels,minlength=3)
assert len(centers)==3 and counts.sum()==len(X) and np.all(counts>0)
print('Notebook JSON valid; all code cells compile.')
print('K-Means logic check: centers=',centers.shape,'counts=',counts.tolist(),'iterations=',n_iter)
print('Code cells:',len(code_cells),'Total cells:',len(nb['cells']))
