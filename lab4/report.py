"""Observer tables for the matched contact experiment."""
from contact import MODES,CHECKS
from statistics import mean
import json

def symbol(n):
    return f'{n//4}{n%4}'

def report(runs):
    def avg(mode,n,key):
        return mean(r[mode][CHECKS.index(n)][key] for r in runs)
    print("# Experiment 005 · What happens after contact?\n")
    print(f"{len(runs)} matched worlds per condition. Accuracy probes equally weight all 96 directed cross-group pairs and 16 targets unless specified. Within-group probes cover the other 36 directed pairs.\n")
    print("## Cross-group accuracy over time\n")
    print("| Condition | "+" | ".join(map(str,CHECKS))+" |")
    print("|---|"+"---:|"*len(CHECKS))
    for m in MODES:
        print(f"| {m} | "+" | ".join(f"{avg(m,n,'cross'):.2%}" for n in CHECKS)+" |")
    print("\n## Final probes after 6,000 contacts\n")
    print("| Condition | Seen | Held out | Within group | Original entries retained | Perfect readers out of 12 |")
    print("|---|---:|---:|---:|---:|---:|")
    for m in MODES:
        print(f"| {m} | "+" | ".join(f"{avg(m,6000,k):.2%}" for k in ('seen','novel','home','retained'))+f" | {avg(m,6000,'perfect_destinations'):.2f} |")
    print("\nA perfect reader here means all incoming cross-group messages decode correctly for all 16 meanings, including any configured relay.\n")
    print("## Convergence without a translator\n")
    shared=[r for r in runs if r['mix'][-1]['dialects']==1]
    inherited=sum(r['merged'][0] in r['initial'] for r in shared)
    print(f"All 12 dictionaries became identical in {len(shared)} worlds. Of those, {inherited} matched an original dictionary and {len(shared)-inherited} differed from every initial dictionary. A new mapping need not imply a new grammar.\n")
    print("| Contacts | Within group | Across groups | Original entries retained | Mean distinct dictionaries |")
    print("|---:|---:|---:|---:|---:|")
    for n in CHECKS:
        print(f"| {n} | "+" | ".join(f"{avg('mix',n,k):.2%}" for k in ('home','cross','retained'))+f" | {avg('mix',n,'dialects'):.2f} |")
    print("\n## Actual cross-group traffic during adaptation\n")
    print("These totals pool observed deliveries, including early mistakes, on the 12 training targets. Costs count four bits per two-symbol word or label and exclude metadata, local compute and within-group traffic.\n")
    print("| Condition | Correct / attempts | Accuracy | Bits / attempt | Bits / correct delivery |")
    print("|---|---:|---:|---:|---:|")
    for m in MODES:
        h,n,b=[sum(r[m][-1][k] for r in runs) for k in ('hits','attempts','bits')]
        print(f"| {m} | {h:,} / {n:,} | {h/n:.2%} | {b/n:.0f} | {b/h:.2f} |")
    print("\n## Example · World 0\n")
    print("One representative per group, agents 0, 4 and 8. The relay translates the original A word into B. The last column shows agent 0 after mixing in the separate no-relay condition. Bold meanings were withheld.\n")
    print("| Meaning | A | B | C | A to B relay | Mixed |\n|---|---|---|---|---|---|")
    r=runs[0]
    for t in range(16):
        a,b,c=[r['initial'][k][t] for k in (0,4,8)]
        label=symbol(t) if t%5 else '**'+symbol(t)+'**'
        print(f"| {label} | "+" | ".join(map(symbol,[a,b,c,r['translation'][a],r['merged'][0][t]]))+" |")
    print("\n## Seed audit · final cross-group accuracy\n")
    print("| Seed | Initial dictionaries | Final mixed dictionaries | "+" | ".join(MODES)+" |")
    print("|---:|---:|---:|"+"---:|"*len(MODES))
    for i,r in enumerate(runs):
        print(f"| {i} | {r['mix'][0]['dialects']} | {r['mix'][-1]['dialects']} | "+" | ".join(f"{r[m][-1]['cross']:.2%}" for m in MODES)+" |")

if __name__=='__main__':
    with open('runs.json') as stream:
        report(json.load(stream))
