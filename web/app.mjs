import {get,options,data,fmt,stats,table,barlist,link,csv,initial,share,failure} from './ui.mjs?v=ny';
import {filterGroups,counts,percent} from './model.mjs';
import {renderRoutes,renderTraceExample} from './route.mjs?v=ny';
const controls=['date','source','destination','kind','direction'];
let state,anchors,observations,visible=[],previousDirection=initial.get('direction')||'',sequence=0;
const key=g=>g.from+'-'+g.to;
const label=id=>{const a=anchors.get(id);return a.city+' · AS'+a.network};
async function loadDate(day){if(!observations.has(day))observations.set(day,await data(day));return observations.get(day)}
function stepDate(delta){
 const date=get('date'), next=state.dates[state.dates.indexOf(date.value)+delta];
 if(!next)return;
 date.value=next;
 date.dispatchEvent(new Event('change',{bubbles:true}));
}
async function render(){
 const version=++sequence,day=get('date').value;
 get('prev').disabled=day===state.dates[0];
 get('next').disabled=day===state.dates.at(-1);
 const previous=state.dates[state.dates.indexOf(day)-1];
 await Promise.all([loadDate(day),...(previous?[loadDate(previous)]:[])]);
 if(version!==sequence)return;
 const edition=observations.get(day),groups=filterGroups(edition.groups,get('source').value,get('destination').value,get('kind').value);
 visible=[...groups].sort((a,b)=>(b.us/Math.max(1,b.reached))-(a.us/Math.max(1,a.reached))||label(a.from).localeCompare(label(b.from))||label(a.to).localeCompare(label(b.to)));
 const totals=counts(visible);
 stats([[fmt(totals.n),'Published traces'],[fmt(totals.reached),'Reached destination'],[fmt(totals.us),'Reached with US exchange evidence'],[percent(totals.us,totals.reached),'Share of reached traces in selection']]);
 get('matches').textContent=fmt(visible.length)+' sampled directions for '+day+', 18:00–20:00 UTC. Select a source to see its route comparison.';
 table('records',['Source','Destination','Reached / observed','US evidence','Share of reached'],visible.map(g=>{
 const a=link(label(g.from),'?date='+day+'&direction='+key(g));a.addEventListener('click',e=>{e.preventDefault();previousDirection=key(g);get('direction').value=previousDirection;detail();get('direction').focus()});
 return [a,label(g.to),g.reached+' / '+g.n,g.us,percent(g.us,g.reached)]}));
 options('direction',visible.map(g=>[key(g),label(g.from)+' → '+label(g.to)]),previousDirection);detail();
}
function detail(){
 const g=visible.find(r=>key(r)===get('direction').value);previousDirection=get('direction').value;
 const day=get('date').value,edition=observations.get(day);
 if(!edition)return;
 const reverse=g&&edition.groups.find(r=>r.from===g.to&&r.to===g.from);
 renderRoutes(g,reverse,anchors);
 get('reverse').hidden=!reverse;
 if(reverse){
  const query=new URLSearchParams({date:day,source:reverse.from,destination:reverse.to,kind:'all',direction:key(reverse)});
  get('reverse').href='?'+query+'#route-title';
 }
 const destination=g&&anchors.get(g.to);
 const example=g?.example;
 renderTraceExample(g,destination,example?traceUrl(destination,g.from,example.timestamp,example.timestamp+1):null);
 get('finding').textContent=g?g.reached+' of '+g.n+' traces reached the destination. '+g.us+' had US exchange evidence, '+g.ca+' had Canadian exchange evidence, and '+g.unmatched+' had neither. Each bar counts reached traces matching that exchange.':'No directional sample matches these filters.';
 barlist('evidence',g?Object.entries(g.evidence).sort((a,b)=>b[1]-a[1]):[]);
 const previous=state.dates[state.dates.indexOf(day)-1];
 const baseline=g&&previous?observations.get(previous)?.groups.find(r=>key(r)===key(g)):null;
 const earlier=get('earlier');earlier.replaceChildren();
 if(baseline){
  earlier.append('Earlier sample ('+previous+'): '+baseline.us+' of '+baseline.reached+' reached traces had US exchange evidence. ');
  if(baseline.reached&&g.reached&&g.us&&!baseline.us)earlier.append('US exchange evidence first appears between these two samples. ');
  const q=new URLSearchParams(location.search);q.set('date',previous);q.set('kind','all');q.set('direction',key(g));
  earlier.append(link('Open that sample','?'+q));
 }else if(g)earlier.textContent=previous?'This direction has no observation in the preceding sample.':'This is the earliest stored sample.';
 get('sources').replaceChildren(link('Same-day PeeringDB snapshot',edition.source));
 if(g){const start=Date.parse(day+'T18:00:00Z')/1000;
 get('sources').append(' · ',link('Original published results for this direction',traceUrl(destination,g.from,start,start+7199)),' · ',link('RIPE Atlas measurement','https://atlas.ripe.net/measurements/'+destination.measurement));}share(controls);
}
function traceUrl(destination,probe,start,stop){return 'https://atlas.ripe.net/api/v2/measurements/'+destination.measurement+'/results/?'+new URLSearchParams({start,stop,probe_ids:probe})}
async function start(){state=await data('status');anchors=new Map(state.anchors.map(a=>[a.probe,a]));observations=new Map();
 options('date',[...state.dates].reverse().map(day=>[day,day]),initial.get('date'));
 const choices=[...anchors.keys()].map(id=>[id,label(id)]).sort((a,b)=>a[1].localeCompare(b[1]));
 for(const id of ['source','destination'])options(id,[['','All anchors'],...choices],initial.get(id));
 const kind=initial.get('kind');if([...get('kind').options].some(o=>o.value===kind))get('kind').value=kind;
 get('archive-credit').replaceChildren('The CAIDA UCSD PeeringDB Dataset, '+state.dates[0]+' to '+state.dates.at(-1)+'. ',link('CAIDA dataset record','https://www.caida.org/catalog/datasets/peeringdb/'));
 get('stamp').textContent=fmt(state.count)+' archived trace observations · '+state.dates.length+' sample dates · '+state.anchors.length+' Canadian anchors in the panel · Retrieved '+state.retrieved;
 get('prev').onclick=()=>stepDate(-1);
 get('next').onclick=()=>stepDate(1);
 for(const id of controls.slice(0,-1))get(id).onchange=()=>render().catch(failure);get('direction').onchange=detail;
 get('export').onclick=()=>csv('boomerang-'+get('date').value,['UTC date','Source anchor','Destination anchor','Source','Destination','Traces','Reached','US match','Canada match','Neither match'],visible.map(g=>[get('date').value,g.from,g.to,label(g.from),label(g.to),g.n,g.reached,g.us,g.ca,g.unmatched]));await render();
 // The route comparison and records above the case arrive after the initial anchor jump.
 if(location.hash==='#new-york')get('new-york').scrollIntoView();
}start().catch(failure);
