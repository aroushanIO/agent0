from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
c=Canvas('Experiment-022.pdf',pagesize=(612,792))
c.setTitle('Agent0 | Experiment 022 | When partners change')
ink='#132E40';green='#007467'
def line(y,t,size=11,b=False,col=ink,x=42):
 c.setFillColor(col);c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.drawString(x,y,t)
def para(y,t,size=11):
 for s in simpleSplit(t,'Helvetica',size,525):
  line(y,s,size);y-=size+4
line(746,'AGENT0    /    EXPERIMENT 022                                      13 DEC 2026    /    OFFLINE STUDY',10,True,green)
import csv
d={(r['mode'],r['measure']):float(r['mean']) for r in csv.DictReader(open('summary.csv'))}
tr=list(csv.DictReader(open('transfer.csv')))
cross=sum(int(r['correct']) for r in tr)/sum(int(r['trials']) for r in tr)
m=lambda k:d['mix',k]
line(702,'When partners change',29,True)
para(671,f"Agents who trained with 40 partners understood familiar instructions from a new partner in their population {m('new_train'):.1%} of the time. When the instruction was also new, accuracy fell to {m('new_test'):.1%}. Partner rotation helped most on familiar instructions.")
line(604,'How often did receivers recover all three fields?',15,True)
rows=[['Training partners','Known partner','New partner','New partner']]
for k,label in zip(['fixed','circle','mix'],['1 fixed partner','5 in a local group','40 across the population']):
 rows.append([label]+[f'{d[k,a]:.2%}' for a in ['known_train','new_train','new_test']])
for i,row in enumerate(rows):
 y=573-i*32
 c.setFillColor(ink if not i else '#D6F2EB' if i==3 else '#F0F5F7' if i%2 else '#FFFFFF');c.rect(42,y-15,528,31,fill=1,stroke=0)
 for j,s in enumerate(row):
  c.setFillColor('white' if not i else ink);c.setFont('Helvetica-Bold' if i in (0,3) else 'Helvetica',10)
  if j:
   x=[0,297,427,558][j];c.drawRightString(x,y-(5 if i else 0),s)
   if not i:
    c.setFont('Helvetica',9);c.drawRightString(x,y-11,'New instruction' if j==3 else 'Familiar instruction')
  else:c.drawString(49,y-5,s)
para(438,'Each population had 50 senders and 50 receivers. Every agent trained for 400 rounds. We reserved the same 500 pairings for evaluation across all three schedules. Each population saw 48 of 64 possible instructions during training.')
line(372,'Did separate populations understand each other?',15,True)
para(348,f'In a follow-up, we paired senders and receivers from different populations that had trained with 40 partners each. Even on instructions both populations had practiced, accuracy was {cross:.2%}. Uniform guessing would score 1.56%.')
line(284,'Agreement can coexist with mistakes',15,True)
para(260,f"On unseen instructions, an average of {m('consensus_test'):.1%} of senders in a widely mixed population used the same message. Yet receivers decoded only {m('new_test'):.1%} correctly with new partners. None of the 500 senders in those populations consistently used one distinct position for each field across all 64 instructions.")
para(186,'For Agent0, test a new partner on examples both sides know before trusting the same codes across groups. Test new combinations separately.')
c.setStrokeColor(green);c.line(42,133,570,133)
para(114,'METHOD   /   Ten independent populations were each trained under three schedules. A sender encoded three four-way fields using three symbols from a four-symbol alphabet. Training maximized the expected fraction of correct fields. Evaluation required all three. The cross-population test covered 90 ordered group pairs. This offline simulation measures abstract messages, with no live models or token accounting.',9.5)
c.save()
