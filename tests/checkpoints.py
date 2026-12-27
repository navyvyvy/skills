"""Evidence is scoped by a recorded action suffix, never by the candidate value."""
from pathlib import Path
import os
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/verify/scripts'))
from rules import decide, extract, unpack

def trial(rows, actions=None):
    frames = [dict(probe='panel',values={'p.x':x,'p.y':y}) for x,y in [(0,0),(4,8),(0,8)]]
    if actions is not None:
        for row in frames:
            row['after'] = actions
    return decide(frames, rows)

with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'test.lua'
    p.write_text('open("old");load()\nassert(p.x==0 and p.y==0)\n'
                 'open("new");load()\nassert(p.x==4 and p.y==8)\n')
    rows=list(extract(p))
    assert trial(rows)['status']=='review' and len(trial(rows)['checkpoints'])==2
    assert trial(rows,[['load']])['matches']==2
    good=[['open','new'],['load']]
    assert trial(rows,good)['status']=='partial'
    assert trial(rows,good[::-1])['status']=='review'
    assert trial(rows,[['open','old'],['load']])['status']=='review'
    assert trial(rows,good)['checkpoint']['line']==3
    left=dict(probe='panel',values={'p.x':0},after=good)
    right=dict(left,after=good[::-1])
    assert unpack(left)[0]!=unpack(right)[0]
    assert decide([left,left,right],rows)['status']=='review'
    for invalid in [[],[[]],['bad'],[['']],[[None]],[[{}]]]:
        try:
            unpack(dict(left,after=invalid))
        except ValueError:
            continue
        raise AssertionError('malformed sequence accepted')
    p.write_text('-- ignored;open("new");load()\nassert(p.x==4 and p.y==8)\n')
    assert trial(list(extract(p)),good)['status']=='review'
    if os.getenv('VERIFY_TYPESCRIPT'):
        js=Path(tmp)/'test.mjs'
        ts=Path(os.environ['VERIFY_TYPESCRIPT'])
        block='assert.equal(p.x,4);assert.equal(p.y,8);'
        js.write_text("open('old');load();assert.equal(p.x,0);open('new');await load();"+block)
        rows=list(extract(js,ts))
        assert trial(rows,good)['status']=='partial'
        assert trial(rows,[['load']])['status']=='review'
        js.write_text("open('new');load();"+block+"open('new');load();"+block)
        assert trial(list(extract(js,ts)),good)['status']=='review'
        js.write_text("open('new');reset = true;load();"+block)
        assert trial(list(extract(js,ts)),good)['status']=='review'
        print('JS checkpoint checks passed')
print('Sequence and ambiguity checks passed')
