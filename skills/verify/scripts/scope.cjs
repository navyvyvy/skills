// Conservative routing over discovered actions only. A goal is never a selector.
const review=reason=>{throw Error('Review required: '+reason)};
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/\s+/g,' ').trim();
function matches(q,label){
  const s=norm(label||'');
  if(!s||s.length<2)return false;
  if(/^[\w-]+$/.test(s))return q.split(/[^\w-]+/).includes(s);
  return q.includes(s);
}
function select(meta,flows,goal){
  const q=norm(goal);
  if(!q||q.length>240||/취소해|건드리지|말고|제외|빼고|하지 마|하지마|금지|삭제|초기화|결제|전송|(?:^|\s)(?:not|except|skip|without|avoid|delete|reset|pay|send)\b/.test(q))
    review('use one positive target');
  const ko=/한국어|한글|국문|한영|\b(?:ko|korean)\b/.test(q);
  const en=/영어|영문|한영|\b(?:en|english)\b/.test(q);
  const both=/두 언어|양쪽 언어|both languages/.test(q)||ko&&en;
  const switching=/언어 전환|언어 왕복|언어 변경|switch language|language switch|round.trip/.test(q);
  const asksDetail=s=>/설명|안내|상세|도움말|\b(?:info|guide|help|details)\b/.test(s);
  const initial=meta.language;
  const other=[...new Set(meta.langs.filter(v=>v!==initial))];
  const locales=both?(ko&&en?['ko','en']:[initial,...other]):en?['en']:ko?['ko']:switching?other:[initial];
  if(!locales.length||both&&locales.length!==2||!both&&locales.length!==1)
    review('ambiguous languages');
  for(const v of locales)if(v!==initial&&[v,initial].some(l=>meta.langs.filter(k=>k===l).length!==1))
    review('no reversible language control');
  const choices=[];
  for(const t of meta.links){
    if([t.label,t.id,t.b].some(v=>matches(q,v)))choices.push(t);
  }
  for(const f of flows){
    const aliases=[f.opener,f.dialog,f.follow?.ready?.slice(1)];
    if(aliases.some(s=>matches(q,s)))choices.push({...f,kind:'test'});
  }
  if(choices.length>1)review('multiple matching routes');
  const target=choices[0];
  // A label such as Details can itself be the target, not a child action.
  const detail=asksDetail(target?.label?q.replace(norm(target.label),''):q);
  if(!target){
    if(detail||/창|대화상자|설정|패널|탭|도구|dialog|settings|panel|\btab\b/.test(q))
      review('requested control not found');
    const remainder=q.replace(/한국어|한글|국문|영어|영문|한영|두 언어|양쪽 언어|언어|왕복|전환|변경|확인|복귀|원복|검사|테스트|검증|화면|다시|기본|으로|에서|까지|만|로|해줘|해 줘|\b(?:en|ko|english|korean|languages?|switch|change|both|to|and|back|test|check|round.trip|only)\b|[\s.,·→]/g,'');
    if(remainder||(!switching&&!ko&&!en&&!both))review('no matching route');
  }
  if(target&&/(?:그리고|동시에|추가로|및|\balso\b|\bas well as\b)/.test(q))review('split compound requests');
  if(detail&&!target?.follow)review('missing information checkpoint');
  if(switching&&locales.length===1&&locales[0]===initial)review('no language change');
  const route=[{name:'initial',ready:'body',source:'entry',scope:{locales,target:target?.id||target?.opener||'language',detail}}];
  const switchTo=v=>route.push({name:'language '+v,lang:v,click:'button[data-lang="'+v+'"]',ready:'html[lang="'+v+'"]',source:'language control'});
  for(const v of [...locales].sort((a,b)=>Number(b===initial)-Number(a===initial))){
    if(v!==initial)switchTo(v);
    if(target){
      const t=target;
      const add=step=>route.push({...step,name:(v?v+' ':'')+step.name});
      if(t.kind==='dialog'){
        add({name:'open '+t.id,click:'#'+t.b,ready:'#'+t.id+'[open]',source:'aria-controls + dialog'});
        add({name:'close '+t.id,close:'#'+t.id,ready:'#'+t.b,source:'dialog close button'});
      }else if(t.kind==='test'){
        add({name:'open '+t.opener,role:t.opener,dialog:t.dialog,source:t.source});
        if(detail)add({name:'inspect '+t.opener,...t.follow,source:t.source});
        add({name:'close '+t.opener,closeRole:t.dialog,returnRole:t.opener,source:t.source});
      }else{
        const active=meta.links.filter(x=>x.kind==='tab'&&x.active);
        if(active.length!==1)review('tab return path is unclear');
        for(const tab of t.active?[t]:[t,active[0]]){
          add({name:'tab '+tab.id,click:'#'+tab.b,ready:'#'+tab.id,selected:true,source:'tab + aria-controls'});
        }
      }
    }
    if(v!==initial)switchTo(initial);
  }
  if(route.length<2)review('no matching transition');
  return route;
}
module.exports={select};
