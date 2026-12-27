const round=n=>Math.round(n*10)/10;
function key(n){
  const parts=[];
  while(n&&n.parentElement){
    if(n.id){parts.push('#'+n.id);break}
    const role=n.getAttribute('data-testid');
    if(role){parts.push('test:'+role);break}
    parts.push(n.localName+':'+([...n.parentElement.children].indexOf(n)+1));
    n=n.parentElement;
  }
  return parts.reverse().join('/');
}
function measure(d){
  const view=d.defaultView,style=n=>view.getComputedStyle(n);
  const controls=[...d.querySelectorAll('button,[role=button],[role=tab],a[href],input:not([type=hidden]),select,textarea,label[for],summary,.ui-button,[data-verify]')];
  const rows=Object.create(null), nodes=new Map(),duplicates=[];
  for(const el of controls){
    const b=el.getBoundingClientRect(), s=style(el);
    if(b.width<1||b.height<1||s.visibility!=='visible'||el.closest('[inert]'))continue;
    let hidden=false,box={left:b.left,right:b.right,top:b.top,bottom:b.bottom};
    for(let p=el;p;p=p.parentElement){
      const t=style(p),r=p.getBoundingClientRect();
      if(+t.opacity===0){hidden=true;break}
      for(const [axis,start,end] of [['X','left','right'],['Y','top','bottom']]){
        if(['hidden','clip'].includes(t['overflow'+axis])){
          box[start]=Math.max(box[start],r[start]);box[end]=Math.min(box[end],r[end]);
        }
      }
    }
    if(hidden||el.closest('details:not([open])')&&!el.closest('summary'))continue;
    const id=key(el);
    if(Object.hasOwn(rows,id)){duplicates.push(id);continue}
    const walker=d.createTreeWalker(el,4),rects=[];
    let text;
    while(text=walker.nextNode()){
      if(!text.nodeValue.trim()||text.parentElement.closest('svg,script,style,[aria-hidden=true]'))continue;
      const parentStyle=style(text.parentElement);
      if(parentStyle.visibility!=='visible'||+parentStyle.opacity===0)continue;
      const range=d.createRange();range.selectNodeContents(text);
      for(const rect of range.getClientRects())if(rect.width>1&&rect.height>1)rects.push(rect);
    }
    let edge=0,dx=null,dy=null;
    if(rects.length){
      const left=Math.min(...rects.map(r=>r.left)),right=Math.max(...rects.map(r=>r.right));
      const top=Math.min(...rects.map(r=>r.top)),bottom=Math.max(...rects.map(r=>r.bottom));
      dx=round((left+right-b.left-b.right)/2);dy=round((top+bottom-b.top-b.bottom)/2);
      edge=round(Math.max(0,box.left-left,right-box.right,box.top-top,bottom-box.bottom));
    }
    const pad=['Left','Right','Top','Bottom'].map(k=>round(parseFloat(s['padding'+k])));
    const owner=el.parentElement.closest('label');
    const label=owner?.getBoundingClientRect();
    const outsideLabel=label&&label.width&&label.height?round(Math.max(0,label.left-b.left,b.right-label.right,label.top-b.top,b.bottom-label.bottom)):0;
    rows[id]={outsideLabel,pad,dx,dy,edge,lines:rects.length,overlap:[],size:[round(b.width),round(b.height)],position:[round(b.left),round(b.top)],clip:round(Math.max(0,box.left-b.left,b.right-box.right,box.top-b.top,b.bottom-box.bottom))};
    nodes.set(id,el);
  }
  for(const [id,el] of nodes){
    const a=el.getBoundingClientRect();
    for(const sibling of el.parentElement.children){
      if(sibling===el)continue;
      const other=key(sibling);
      if(!nodes.has(other))continue;
      const b=sibling.getBoundingClientRect();
      const x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(x>1&&y>1)rows[id].overlap.push(other);
    }
  }
  return {rows,duplicates,width:view.innerWidth};
}
