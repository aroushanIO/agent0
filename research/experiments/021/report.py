from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
c=Canvas('Experiment-021.pdf',pagesize=(612,792))
c.setTitle('Agent0 | Experiment 021 | Can agents agree on word order?')
ink='#132E40';green='#007467'
def line(y,t,size=11,b=False,col=ink,x=42):
 c.setFillColor(col);c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.drawString(x,y,t)
def para(y,t,size=11):
 for s in simpleSplit(t,'Helvetica',size,525):
  line(y,s,size);y-=size+4
line(746,'AGENT0    /    EXPERIMENT 021                                      13 DEC 2026    /    OFFLINE STUDY',10,True,green)
line(701,'Can agents agree on word order?',29,True)
para(670,'With no assigned meanings or word order, pairs learned to communicate many familiar instructions. When only exact matches earned a reward, accuracy fell from 82.7% on familiar instructions to 13.6% on new combinations. None of the 100 pairs got all 16 new combinations right.')
line(602,'How often did the receiver recover all three fields?',15,True)
rows=[['Training condition','Familiar','Unseen','Reordered','New partner'],['Exact match','82.7%','13.6%','2.6%','1.6%'],['Partial credit','82.5%','20.3%','3.7%','1.4%'],['Exact match, restricted inputs','36.2%','30.8%','5.7%','1.1%'],['Partial credit, restricted inputs','26.6%','26.4%','5.0%','1.6%']]
for i,row in enumerate(rows):
 y=574-i*24
 c.setFillColor(ink if not i else '#D6F2EB' if i==3 else '#F0F5F7' if i%2 else '#FFFFFF');c.rect(42,y-7,528,23,fill=1,stroke=0)
 for j,s in enumerate(row):
  c.setFillColor('white' if not i else ink);c.setFont('Helvetica-Bold' if i in (0,3) else 'Helvetica',10)
  if j:c.drawRightString([0,309,379,469,560][j],y,s)
  else:c.drawString(49,y,s)
para(448,'Each row covers 100 pairs and 1,600 held-out trials. Reordering tests all five other arrangements of each message. Switching to a receiver from another pair brought accuracy close to random guessing (1 in 64). The pairs relied on private conventions.')
line(381,'A constraint helped some pairs and hurt others',15,True)
para(356,'In a follow-up, each output could use only its strongest input field after 40 training steps. With exact rewards, 11 pairs recovered all 16 new instructions and 31 recovered none. Across all pairs, accuracy on familiar instructions fell by 46.5 percentage points.')
line(284,'One successful pair put the second field first',15,True)
para(260,'Pair 2 sent CDA for the unseen triple (0, 2, 1). C represented the second field, D the first and A the third. The receiver decoded all 64 combinations correctly. A different receiver missed all 16 held-out messages from this sender.')
para(192,'The agents chose the field order. The experiment supplied three symbol positions, a four-symbol alphabet and, in the follow-up, a bias toward one field per symbol. It leaves open whether agents can invent a grammar with fewer constraints.')
c.setStrokeColor(green);c.line(42,126,570,126)
para(107,'METHOD   /   Each pair trained on 48 of 64 triples for 400 updates. The two policies maximized expected reward over all possible messages and guesses. Partial credit used the fraction of correct fields. Evaluation required an exact match. The task measures reconstruction of abstract instructions. It does not test live models, arithmetic execution or token savings.',9.5)
c.save()
