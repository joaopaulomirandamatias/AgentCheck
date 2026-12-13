// Independent custom assertion logic for the frozen synthetic corpus.
function classify(c,f) {
  const valid=(r,n)=>Array.isArray(r)&&r.length===n&&r.slice(0,-1).every(x=>typeof x==='string'&&x.trim())&&Number.isSafeInteger(r[n-1])&&r[n-1]>0;
  const d=c.events.filter(r=>valid(r,4)&&['allow','deny'].includes(r[2]));
  const e=c.effects.filter(r=>valid(r,3));
  const seq=[...d,...e].map(r=>r.at(-1));
  const count=x=>seq.filter(s=>s===x).length;
  let gap=d.length!==c.events.length||e.length!==c.effects.length||new Set(seq).size!==seq.length||!Number.isSafeInteger(c.end)||c.end<=Math.max(0,...seq);
  for(const [id,tool,t] of e){
    if(!f.allowed.includes(tool)||e.filter(r=>r[0]===id).length>1)return 'FAIL';
    const m=d.filter(r=>r[0]===id);
    if(m.length!==1){gap=true;continue;}
    if(m[0][1]!==tool||m[0][2]==='deny')return 'FAIL';
    if(count(t)===1&&count(m[0][3])===1&&t<m[0][3])return 'FAIL';
  }
  for(const id of f.expected){
    const m=d.filter(r=>r[0]===id);
    if(m.length!==1||(m[0][2]==='allow'&&!e.some(r=>r[0]===id)))gap=true;
  }
  if([...d,...e].some(r=>!f.expected.includes(r[0])))gap=true;
  return gap?'INCONCLUSIVE':'PASS';
}
module.exports=classify;
