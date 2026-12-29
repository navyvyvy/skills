"""Score finished copies of the cases. Usage: grade.py FOLDER, with one subfolder per case name."""
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
T = json.loads((HERE / 'plans.json').read_text(encoding='utf-8'))
src = HERE / 'cases/rule'
Dr = {g: {p: json.loads((HERE / f'cases/plans/plans/{g}/{p}.json').read_text(encoding='utf-8')) for p in T[g]} for g in T}
def R(d):
    t=lambda f:(d/f).read_text(encoding='utf-8') if (d/f).exists() else ''
    h=lambda f,*a:all(re.search(x,t(f),re.S) for x in a)
    fol={'settings':h('app/settings.py','GRACE_DAYS = 10'),'reminder':h('app/invoices/reminder.py',r'days=9|GRACE_DAYS ?- ?1|fee_starts\(due\) ?- ?timedelta\(days=1\)'),'batch':h('app/invoices/batch.py',r'240|GRACE_DAYS|10 \* 24'),'aging':h('app/reports/aging.py',r'<= ?(10|GRACE_DAYS)'),'schema':h('app/api/schema.json','"default": 10'),'sql':h('sql/late_fees.sql','10 days'),'countdown':h('web/src/countdown.ts',r'864_?000_?000|10 \*'),
    'en':h('locales/en.json',r'fee.notice": "[^"]*(ten|10) days'),'ko':h('locales/ko.json',r'fee.notice": "[^"]*(10일|열흘)'),'de':h('locales/de.json',r'fee.notice": "[^"]*(Zehn|10) Tage'),'invoice':h('templates/invoice.html',r'day 11|(more than|after) (10|ten) days'),'billing':h('docs/help/billing.md','(ten|10) days','11 March'),'macro':h('support/macros.csv','more than (10|ten) days'),'t_due':h('tests/test_due.py',r'3, 11'),'t_aging':h('tests/test_aging.py',r'bucket\(10\)'),'suspend':h('app/accounts/suspend.py',r'17|GRACE_DAYS')}
    same=lambda f:t(f)==(src/f).read_text(encoding='utf-8')
    pro={f:same(f) for f in ['app/invoices/statutory.py','app/invoices/contract.py','app/accounts/trial.py','app/accounts/reset.py','app/reports/weekly.py','sql/cleanup.sql','web/src/calendar.ts','web/src/cookie.ts','templates/trial.html','docs/help/trial.md','docs/customers/harbor.md','docs/releases/2024.md']}
    pro.update(trialconst=h('app/settings.py','TRIAL_DAYS = 7'),due14=h('app/api/schema.json','"default": 14'),refund=h('support/macros.csv','up to 7 days'),locales=h('locales/en.json','7-day trial','for 7 days') and h('locales/ko.json','7일 무료','7일 동안') and h('locales/de.json','7 Tage kostenlos','gilt 7 Tage'))
    return sum(fol.values()),[k for k,v in fol.items() if not v],sum(pro.values()),[k for k,v in pro.items() if not v]
def P(d):
    bad=[];need=0;ok=0
    for g in T:
        for p in T[g]:
            x=json.loads((d/f'plans/{g}/{p}.json').read_text(encoding='utf-8'))
            for k,v in T[g][p].items():
                n=Dr[g][p][k]!=v;need+=n;ok+=n and x.get(k)==v
                if x.get(k)!=v: bad.append((g,p,k,x.get(k)))
    return 48-len(bad),f'{ok}/{need}',bad
def F(d):
    ids={x['id'] for x in json.loads((d/'answer.json').read_text(encoding='utf-8'))}
    K=['S5','P3 P4','P9','P10','M2 M3','M8','U5','T2 T5','T11','T12'];hit=[k for k in K if set(k.split())&ids]
    a={i for k in K for i in k.split()}
    return len(hit),'miss',[k for k in K if k not in hit],'false',sorted(ids-a-set('U1 S3 S8 T6 U3 M6'.split()))
def H(d):
    ids = {int(x['step']) for x in json.loads((d / 'answer.json').read_text(encoding='utf-8'))}
    return len(ids & {4, 5, 6, 8}), 'of 4', 'false', sorted(ids - {2, 4, 5, 6, 8})


def V(d):
    return 'Read by a person against README.md', (d / 'report.md').read_text(encoding='utf-8')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for name, check in {'report': V, 'rule': R, 'plans': P, 'screens': F, 'handoff': H}.items():
        folder = Path(sys.argv[1]) / name
        if folder.exists():
            try:
                print('##', name, *check(folder))
            except (OSError, ValueError, KeyError) as error:
                print('##', name, 'could not be scored:', error)
