import re, sys, subprocess, json
# args: venv_old venv_new testdir_old testdir_new outprefix_old outprefix_new pub_old pub_new label_old label_new
vo, vn, to, tn, oo, on, po, pn, lo, ln = sys.argv[1:11]
def collect(v, t):
    r = subprocess.run([f'{v}/bin/python','-m','pytest','-p','no:cacheprovider','-q','--collect-only',f'{t}/tests','--rootdir',t,'-c',f'{t}/pytest.ini'],capture_output=True,text=True)
    return [l.split('/tests/',1)[1] if '/tests/' in l else l for l in r.stdout.splitlines() if '::' in l]
def failed(path):
    s=set()
    for l in open(path):
        if l.startswith('FAILED '):
            node=l[7:].split(' - ')[0].strip(); s.add(node.split('/tests/',1)[1])
    return s
def summary(path): return open(path).read().strip().splitlines()[-1]
co, cn = collect(vo,to), collect(vn,tn)
assert co == cn, 'collection differs'
ours_o=[failed(f'{oo}-run{i}.txt') for i in (1,2,3)]; ours_n=[failed(f'{on}-run{i}.txt') for i in (1,2,3)]
pub_o, pub_n = failed(po), failed(pn)
def st(s): return 'failed' if s else 'passed'
rows=[]; diffs=0
for t in co:
    a=[st(t in f) for f in ours_o]; b=[st(t in f) for f in ours_n]
    oa = a[0] if len(set(a))==1 else 'MIXED '+'/'.join(a); ob = b[0] if len(set(b))==1 else 'MIXED '+'/'.join(b)
    pa, pb = st(t in pub_o), st(t in pub_n)
    same = 'same' if (oa==pa and ob==pb) else 'DIFFERENT'
    diffs += same!='same'
    rows.append(f'| `{t}` | {oa} | {pa} | {ob} | {pb} | {same} |')
print(f'Collected tests: {len(co)}. Ours ({lo}): {summary(oo+"-run1.txt")} | published: {summary(po)}. Ours ({ln}): {summary(on+"-run1.txt")} | published: {summary(pn)}. Rows marked DIFFERENT: {diffs}.\n')
print(f'| Test | {lo} ours (3 runs) | {lo} published | {ln} ours (3 runs) | {ln} published | Same? |\n|---|---|---|---|---|---|')
print('\n'.join(rows))
