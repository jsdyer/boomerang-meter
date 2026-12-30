import {fmt, get, link, node} from './ui.mjs?v=ny';
import {percent, usExchanges} from './model.mjs';

function endpoint(title, anchor) {
 const point = node('div', null, 'route-endpoint');
 point.append(node('small', title), node('strong', anchor.city), node('span', 'AS' + anchor.network));
 return point;
}

function card(title, from, to, group) {
 const result = node('article', null, 'route-card');
 const matched = group?.us > 0;
 const header = node('div', null, 'route-card-heading');
 header.append(node('h3', title), node('strong', group ? percent(group.us, group.reached) : '—', matched ? 'route-positive' : ''));
 result.append(header);

 const diagram = node('div', null, matched ? 'route-diagram route-crossing' : 'route-diagram');
 const canada = node('div', null, 'route-canada');
 const points = node('div', null, 'route-points');
 points.append(endpoint('Origin', from), endpoint('Destination', to));
 canada.append(node('p', 'Canada', 'route-country'), points);
 const states = node('div', null, 'route-states');
 if (matched) {
  const wires = node('div', null, 'route-wires');
  wires.setAttribute('aria-hidden', 'true');
  wires.append(node('i'), node('i'));
  states.append(wires);
 }
 states.append(node('p', 'United States', 'route-country'));
 let summary = 'No reverse sample recorded';
 if (group?.reached) summary = matched ? fmt(group.us) + ' of ' + fmt(group.reached) + ' reached traces matched a US exchange' : '0 of ' + fmt(group.reached) + ' reached traces matched a US exchange';
 else if (group) summary = 'No traces reached the destination';
 states.append(node('p', summary, 'route-summary'));
 if (matched) {
  const exchanges = usExchanges(group);
  if (exchanges.length) states.append(node('p', exchanges.map(([name, count]) => name + ' · ' + fmt(count)).join('  /  '), 'route-exchanges'));
 } else if (group?.reached) {
  states.append(node('p', 'Route between anchors remains unlocated.', 'route-exchanges'));
 }
 diagram.append(canada, states);
 result.append(diagram);
 return result;
}

export function renderRoutes(group, reverse, anchors) {
 const region = get('route-comparison');
 if (!group) {
  region.replaceChildren(node('p', 'No recorded direction matches these filters.'));
  return;
 }
 const from = anchors.get(group.from), to = anchors.get(group.to);
 region.replaceChildren(card('Selected direction', from, to, group), card('Reverse direction', to, from, reverse));
}

export function renderTraceExample(group, destination, url) {
 const region = get('trace-example'), sample = group?.example;
 region.hidden = !sample;
 region.replaceChildren();
 if (!sample) return;
 const details = node('details');
 const title = node('summary', 'See the responding hop in one trace');
 const utc = new Date(sample.timestamp * 1000).toISOString().slice(11, 19);
 const proof = node('ol', null, 'trace-hops');
 for (const [hop, name] of sample.usHops) proof.append(node('li', 'Hop ' + hop + ' · ' + name + ' member address'));
 proof.append(node('li', 'Hop ' + sample.destinationHop + ' · ' + destination.city + ' destination responded'));
 const source = node('p');
 source.append(link('Open the ' + utc + ' UTC result at RIPE Atlas ↗', url));
 details.append(title, proof, source);
 region.append(details);
}
