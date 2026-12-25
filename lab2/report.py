from statistics import mean
from random import Random
from math import ceil,log2
import tiktoken
from experiment import WORDS,FIXED,SKEW,UNIFORM,SEEDS,huffman,train,cost

enc=tiktoken.get_encoding("o200k_base")

def tokens(code,w):
    return sum(n*len(enc.encode(x)) for n,x in zip(w,code))/sum(w)

def report():
    print("# Experiment 003 · Measurements\n")
    print("Each learned row averages 20 seeded worlds. Wire bits count packed binary or UTF-8 payloads. Text tokens use o200k_base for one standalone command at a time. A bit string shown to a language model is a string of digits.\n")
    for name,w in [('Uniform',UNIFORM),('Skewed',SKEW)]:
        runs=[train(i,w) for i in SEEDS]
        avg=lambda key:mean(r[key] for r in runs)
        opt=huffman(w)
        text=cost(WORDS,w)*8
        ent=-sum(n/sum(w)*log2(n/sum(w)) for n in w)
        print(f"## {name} demand\n")
        print("| Payload | Wire bits / command | Text tokens / command |")
        print("|---|---:|---:|")
        for label,c,scale in [('English',WORDS,8),('Fixed binary',FIXED,1),('Huffman',opt,1)]:
            print(f"| {label} | {cost(c,w)*scale:.4f} | {tokens(c,w):.4f} |")
        print(f"| Learned | {avg('bits'):.4f} | {mean(tokens(r['example'],w) for r in runs):.4f} |")
        print(f"\n- Entropy is {ent:.4f} bits. {sum(abs(r['bits']-cost(opt,w))<1e-9 for r in runs)}/20 learned codes match Huffman length.")
        print(f"- Mean decoding accuracy went from {avg('initial'):.2%} on balanced targets to {avg('accuracy'):.2%} on this workload. Final range {min(r['accuracy'] for r in runs):.2%} to {max(r['accuracy'] for r in runs):.2%}.")
        print(f"- Payload savings are {1-avg('bits')/text:.2%} against English and {1-avg('bits')/3:.2%} against fixed binary.")
        print(f"- Learning used {avg('attempts'):,.0f} simulated messages and {avg('training_bits'):,.0f} payload bits per world on average. Mean training accuracy was {mean(r['correct']/r['attempts'] for r in runs):.2%}.")
        for baseline,price in [('English',text),('fixed binary',3),('Huffman',cost(opt,w))]:
            savings=price-avg('bits')
            threshold=f"{ceil(avg('training_bits')/savings):,} further commands" if savings>0 else "never"
            if savings>0:
                print(f"- Recovering the extra training payload against {baseline} at unchanged frequencies takes {threshold}.")
            else:
                print(f"- The training payload is never recovered against {baseline} at unchanged frequencies.")
        if w==SKEW:
            print(f"- Reverse the frequencies without retraining and mean learned length becomes {mean(cost(r['example'],w[::-1]) for r in runs):.4f} bits.")
            print("\n### Batching 100 commands into one text payload\n")
            print("All rows use 20 identical seeded shuffles of the same 100 actions. English uses single spaces. Binary strings are concatenated and decoded by prefix. No prompts, separators between binary codes or model calls.\n")
            batches=[[k for k,n in enumerate(w) for _ in range(n)] for _ in SEEDS]
            for i,seq in enumerate(batches):
                Random(i).shuffle(seq)
            print("| Representation | Mean tokens / batch |")
            print("|---|---:|")
            for label,codes,sep in [('English',[WORDS],' '),('Fixed binary',[FIXED],''),('Huffman',[opt],''),('Learned',[r['example'] for r in runs],'')]:
                lengths=[len(enc.encode(sep.join(c[k] for k in seq))) for c in codes for seq in batches]
                print(f"| {label} | {mean(lengths):.2f} |")
            print("\n### Two learned dictionaries\n")
            print("| Action | Frequency | Fixed | Seed 0 | Seed 1 | Huffman |")
            print("|---|---:|---|---|---|---|")
            for k,word in enumerate(WORDS):
                print(f"| {word} | {w[k]}% | `{FIXED[k]}` | `{runs[0]['example'][k]}` | `{runs[1]['example'][k]}` | `{opt[k]}` |")
        print("\n### Seed audit\n")
        print("| Seed | Accuracy | Bits | Tokens | Training bits |")
        print("|---|---:|---:|---:|---:|")
        for i,r in enumerate(runs):
            print(f"| {i} | {r['accuracy']:.2%} | {r['bits']:.2f} | {tokens(r['example'],w):.2f} | {r['training_bits']:,} |")
        print()

if __name__=='__main__':
    report()
