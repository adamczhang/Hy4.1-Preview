"""Recompute the paired scores offline from public item flags. Run from the dataset root."""
import csv, json, sys
from collections import defaultdict
sys.path.insert(0,'qb-hy41')
from qualitybench import stats
pairs=defaultdict(lambda: ({},{}))
for r in csv.DictReader(open("items.csv")):
    b,c=pairs[r['task']]
    i=r['id']
    assert i not in b
    b[i],c[i]=bool(int(r['baseline_correct'])),bool(int(r['candidate_correct']))
results={k:dict(baseline=stats.score(b),candidate=stats.score(c),paired=stats.paired(b,c)) for k,(b,c) in pairs.items()}
assert results==json.load(open("scores.json"))
print("Verified",sum(len(b) for b,c in pairs.values()),"paired items across",len(results),"tasks")
from math import ceil,isclose
from statistics import median
records=list(csv.DictReader(open('requests.csv')))
for row in json.load(open('metrics.json')):
    m,t=row['model'],row['task']
    all_rows=[r for r in records if r['model']==m and (t=='total' or r['task']==t)]
    assert len(all_rows)==row['attempts']
    assert sum(r['status']=='200' for r in all_rows)==row['successes']
    def check(data,expected):
        i,o,h=[sum(int(r[k] or 0) for r in data) for k in ('input_tokens','output_tokens','explicit_cache_hits')]
        assert (i,o)==(expected['input_tokens'],expected['output_tokens'])
        assert isclose(((i-h)*.07+h*.003+o*.281)/1e6,expected['implied_usd'])
    check(all_rows,row)
    kept=[r for r in all_rows if r['status']=='200' and r['warmup']=='0' and r['prior_lost']=='0' and r['input_tokens'] and r['output_tokens']]
    exp=row['nonwarmup_retained_usage']
    check(kept,exp)
    lat=sorted(float(r['elapsed_s']) for r in kept)
    assert len(lat)==exp['n']==(3 if m=='hy4-flash-dev-1215' and t in ('total','lcb') else 0)+(sum(len(b) for b,c in pairs.values()) if t=='total' else len(pairs[t][0]))
    assert median(lat)==exp['median_s'] and lat[ceil(.95*len(lat))-1]==exp['p95_s']
    assert isclose(exp['output_tokens']/sum(lat),exp['output_tokens_per_request_second'])
print('Verified token usage, implied costs, latency and effective throughput')
def arm(folder):
    data=defaultdict(lambda: ({},{}))
    for r in csv.DictReader(open(folder+'/items.csv')):
        for i,k in enumerate(('baseline','candidate')):
            data[r['task']][i][r['id']]=bool(int(r[k+'_correct']))
    return data
old=arm('../qualitybench')
changes={t:{k:stats.paired({j:old[t][i][j] for j in pairs[t][i]},pairs[t][i]) for i,k in enumerate(('baseline','candidate'))} for t in pairs}
assert changes==json.load(open('temperature_changes.json'))
assert all((r['temperature'],r['top_p'],r['reasoning_effort'],r['max_tokens'])==('0.9','1.0','high','32768') for r in records)
print("Verified sampling fields and within-route changes")
