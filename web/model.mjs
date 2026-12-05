export function filterGroups(rows,source,destination,kind){
 return rows.filter(g=>(!source||g.from===Number(source))&&(!destination||g.to===Number(destination))&&(kind==='all'||g[kind]>0));
}
export function counts(rows){return rows.reduce((t,g)=>({n:t.n+g.n,reached:t.reached+g.reached,us:t.us+g.us}),{n:0,reached:0,us:0})}
export function percent(n,d){return d?(100*n/d).toLocaleString('en-CA',{maximumFractionDigits:1})+'%':'—'}
export function usExchanges(group) {
 // In an older edition names lack country labels. Only US-only samples can supply those names safely.
 const evidence = group.usExchanges ?? (group.us && !group.ca ? group.evidence : {});
 return Object.entries(evidence).sort((a,b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}
