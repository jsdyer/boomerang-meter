import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from refresh import ANCHORS,summarize

class MatchingTests(unittest.TestCase):
    def test_duplicates_incomplete_paths_and_country_overlap(self):
        origin, target=ANCHORS[:2]
        def trace(t, hops):
            return {'prb_id':origin['probe'],'timestamp':t,'msm_id':target['measurement'],'af':4,'dst_addr':'end','result':[{'result':[{'from':x}]} for x in hops]}
        success=trace(100,['west','east','end'])
        groups=summarize([success,success,trace(109,['east'])],target,{'west':('CA','Canada IX'),'east':('US','US IX')},90,120)
        row=groups[0]
        self.assertEqual([row[k]for k in ('n','reached','ca','us','unmatched')],[2,1,1,1,0])
        self.assertEqual(row['evidence']['US IX'],1)
        self.assertEqual(row['usExchanges'],{'US IX':1})

    def test_numbered_example_preserves_observed_us_hop(self):
        origin, target=ANCHORS[:2]
        def trace(t):
            return {'prb_id':origin['probe'],'timestamp':t,'msm_id':target['measurement'],'af':4,'dst_addr':'end',
                    'result':[{'hop':5,'result':[{'from':'known'}]},{'hop':9,'result':[{'from':'end'}]},
                              {'hop':12,'result':[{'from':'later'}]}]}
        [row]=summarize([trace(105),trace(101)],target,{'known':('US','Example IX'),'later':('US','Other IX')},90,120)
        self.assertEqual(row['example'],{'timestamp':101,'destinationHop':9,'usHops':[(5,'Example IX')]})
        self.assertEqual(row['usExchanges'],{'Example IX':2,'Other IX':2})
