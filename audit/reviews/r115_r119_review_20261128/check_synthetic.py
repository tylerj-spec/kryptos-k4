"""Partial ChatGPT review checks; no K4 inputs or target searches.

Run with cwd at the reviewed repository, commit
0a8539a404c8de72de5cfcbb88f759c0e553b228. This is the synthetic audit
code executed in the review, unchanged apart from this explanatory header.
It tests the equations/form construction, not the complete exclusion engine.
"""
import sys,random,itertools,json,subprocess
from pathlib import Path
PIN = '0a8539a404c8de72de5cfcbb88f759c0e553b228'
for rel in ('r112/x112.py', 'r115/x115.py'):
 assert Path(rel).read_bytes() == subprocess.check_output(['git', 'show', PIN + ':' + rel]), rel
sys.path[:0]=['r112','r115']
import x112,x115
rng=random.Random(28115117)
AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ncase=0;same=0;fail=0
for panel in range(2):
 PA=AZ if panel==0 else ''.join(rng.sample(AZ,26))
 CA=AZ if panel==0 else ''.join(rng.sample(AZ,26))
 A={c:i for i,c in enumerate(PA)};B={c:i for i,c in enumerate(CA)}
 for sign in (1,-1):
  typ='VIG' if sign==1 else 'BEAU'
  for u,w,k in itertools.product(AZ,AZ,range(26)):
   upper=A[u];lower=(B[w]-k)*sign%26
   sc=upper==lower
   col_upper=(upper+1)%26 if sc else lower
   col_lower=(upper+1)%26 if sc else upper
   cu=PA[col_upper];cl=CA[(sign*col_lower+k)%26]
   # Check the rank equations against the separately generated pair.
   values=[A[c] for c in AZ]+[B[c] for c in AZ]+[k]
   equations=x112.eqs((0,u,w,cu,cl),typ,'S' if sc else 'N')
   fail+=any((sum(v*values[i] for i,v in d.items())-rhs)%26 for d,rhs in equations)
   fail+=(cu==u)
   same+=sc;ncase+=1
nrec=0;fr=0
for L in range(1,7):
 for trial in range(40):
  a=[rng.randrange(26) for _ in range(L)];d=rng.randrange(26)
  state=[rng.randrange(26) for _ in range(L)];seq=state[:]
  for n in range(L,97):seq.append((sum(a[j-1]*seq[n-j] for j in range(1,L+1))+d)%26)
  t0=rng.randrange(0,20);Q=sorted(rng.sample(range(t0,97),24));t0=Q[0]
  for m in (2,13):
   forms=x115.forms(a,Q,m);pars=seq[t0:t0+L]+[d]
   for n,row in forms.items():fr+=sum(c*v for c,v in zip(row,pars))%m!=seq[n]%m;nrec+=1
assert fail == 0 and fr == 0
print(json.dumps({'reviewed_commit':PIN,'status':'PASS','scope':'Synthetic base-pair equations and recurrence forms; no target replay or complete engine verification.','R117_independent_pair_generator':{'cases':ncase,'same_column':same,'equation_or_selfmap_failures':fail},'R116_recurrence_forms_against_explicit_key':{'form_evaluations':nrec,'failures':fr}},indent=2))
