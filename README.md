# Boomerang Meter

[Compare Canadian anchor directions](https://coolcode.ca/boomerang-meter/)

Explore completed, public IPv4 traceroutes between Canadian RIPE Atlas anchors during a fixed two-hour UTC window. The border diagram compares both measured directions, places detected US exchange evidence below the border, and leaves the intervening route unlocated when the US evidence is absent. Filter by source, destination and exchange evidence, then inspect one direction’s count, denominator and original measurements. Export the selected groups to CSV. The detail compares the same direction with the preceding stored sample and links directly to that date. Each filter and direction is shareable.

<!-- coolcode:guide -->
On November 18, 2026 all eight completed traces from Beauharnois AS16276 to Vancouver AS396993 matched a DE-CIX New York member interface. The border diagram shows that evidence beside the reverse direction, where eight traces reached Beauharnois with no exchange match. Open the annotated hop to view one underlying Atlas result. Compare Toronto and Vancouver over 30 sampled dates. Check why the New York matches support a US crossing and why the reverse path remains uncertain.
<!-- /coolcode:guide -->

The launch covers 7,545 existing observations across October 4, November 11 and November 18, 2026. It uses a fixed panel of 20 operational Canadian anchors with public IPv4 mesh destination measurements identified during the November 19 review. The panel is listed in `scripts/anchors.json`. An absent pair means a sampled time window did not yield records for that direction. The panel omits users’ home connections. Do not generalize its fractions to Canadian internet traffic.

For each destination the collector reads the published Atlas mesh results for this panel from 18:00 to 20:00 UTC. It deduplicates by source probe and measurement timestamp within the destination file. A trace reaches its target if a responding address matches the recorded destination. Only reached traces enter the displayed country-match rates. The full observed and reached denominators are provided.

On the same date the collector builds an address index from the CAIDA PeeringDB archive. It matches a responding public address to a unique named exchange/country combination with a listed operational member interface and facilities all in that one country. A response from the destination itself is excluded from the exchange comparisons. A trace may match both Canadian and US exchanges. A positive result is evidence tied to the reported interface and facility geography. Remote peering, incomplete directory entries, hidden hops and repeated responses limit physical-route inference. Negative results never establish that a path stayed within Canada.

[RIPE Atlas](https://atlas.ripe.net/) supplies the published traces. [CAIDA’s PeeringDB archive](https://www.caida.org/catalog/datasets/peeringdb/) supplies the matching day’s exchange directory. The application links the exact time interval, source probe and measurement for every group. New collections can retain one timestamped reached example per direction when a US exchange responds before the target. The example lists the matching hop numbers, exchange names and destination hop. Its TTL replies can come from alternative routes, and the diagram interpolates neither individual hops nor physical geography. Earlier editions remain readable, with the November 18 and December 2 examples checked directly against the original data. No probes are commissioned.

A daily workflow adds a sample from two days earlier, validates the source results, runs browser checks and preserves earlier editions. `python scripts/refresh.py --date YYYY-MM-DD` collects a past sample. `node --test tests/*.test.mjs`, `python -m unittest discover -s tests` and `python scripts/build.py` check and build the site offline.

## Toronto to Vancouver via New York

[Compare the 30 dates](https://coolcode.ca/boomerang-meter/?date=2026-12-20&direction=6888-6775#new-york). The historical pair is Toronto AS62513 (probe 6888) and Vancouver AS394256 (probe 6775). On November 18, 2026, 8 of 8 westbound traces matched TorIX. From November 19 through December 20 the archive yielded 188 DE-CIX New York matches in 240 completed westbound traces (78.3%). No US exchange matched in 238 completed eastbound traces. The latter result cannot rule out a border crossing.

In December 2026 DE-CIX confirmed the information on its website about its [North American network](https://www.de-cix.net/en/north-america) and [New York access partners](https://www.de-cix.net/en/locations/new-york/). At that time it had no routers or switches in Canada and no partner connections extending its US exchanges into Canada. A confirmed DE-CIX New York exchange address is evidence of US transit for this sample. This interpretation is specific to the operator, period and pair. It does not change the match rules.

The offline build sums the named westbound exchange matches and eastbound US matches separately, dividing each by its direction’s total reached. It uses the original 30 daily files, excluding November 29 and December 14 even if later backfilled. Each count links to the date and direction, with the original measurement window and exchange directory available there. To check the [December 20 example](https://coolcode.ca/boomerang-meter/?date=2026-12-20&direction=6888-6775#route-title), open the responding hop and follow the RIPE Atlas link.

## Earlier Canadian routing research

The [IXmaps research project](https://ixmaps.ca/research.php) studied Canadian-to-Canadian routes via the United States, including privacy and network sovereignty implications. Boomerang Meter is an independent educational project, not a continuation of its dataset.

- Clement, A., and Obar, J. A. (2015). [Canadian Internet “Boomerang” Traffic and Mass NSA Surveillance: Responding to Privacy and Network Sovereignty Challenges](https://doi.org/10.2307/j.ctt15nmj3c.5). In M. Geist (ed.), *Law, Privacy and Surveillance in Canada in the Post-Snowden Era*, University of Ottawa Press, pp. 13–44.
- Clement, A. (2018). [Canadian Network Sovereignty: A Strategy for Twenty-First-Century National Infrastructure Building](https://www.cigionline.org/articles/canadian-network-sovereignty/). Centre for International Governance Innovation.

IXmaps used crowdsourced traceroutes; this tool uses a fixed Canadian Atlas anchor panel and exchange-interface matching. Do not compare percentages directly as a national time series or infer surveillance, routing motives or economic causes from an exchange match. [IX Ledger](https://coolcode.ca/ix-ledger/) provides complementary historical exchange listings and hypothetical public port prices, not actual routing economics.

## Archive citation

The CAIDA UCSD PeeringDB Dataset, 2026-10-04 to 2026-11-18 (launch editions). The application updates this date range as it gains samples. [Dataset record](https://www.caida.org/catalog/datasets/peeringdb/) · [Public data agreement](https://www.caida.org/about/legal/aua/caida_pub_aua.html) · [Report a publication using CAIDA data](https://www.caida.org/catalog/datasets/publications/report-publication/).

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/boomerang-meter/actions) with the [published freshness data](https://coolcode.ca/boomerang-meter/data/status.json).
<!-- /schedule-reliability -->
