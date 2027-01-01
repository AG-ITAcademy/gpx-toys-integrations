"""Exercise cloud, missing mobile evidence and provider failure without network calls."""
import unittest
from unittest.mock import patch
import app


def mock_api(kind,op,course,**args):
    if op=="daylight":
        return {"report":{"departures":[{"finish":"12:00Z","dark_checkpoints":0,"checkpoints":[{},{}]}]}}
    assert args["allow_external"] is True
    if op=="mobile_coverage":
        return {"report":{"tests":0}}
    if op=="snow_cover":
        return {"report":{"estimated_sampled_distance_pct":{"snow":0,"cloud":100,"unknown":0}}}
    raise OSError()


class Checks(unittest.TestCase):
    @patch.object(app,"api",side_effect=mock_api)
    def test_unknown(self,call):
        for lang,t in app.LANG.items():
            call.reset_mock()
            app.gpx_trail(lang,"pass",1,2,False)
            self.assertEqual(call.call_count,1)
            text,report=app.gpx_trail(lang,"pass",1,2,True)
            self.assertEqual(call.call_count,5)
            self.assertIn(t["snow"]+" · "+t["unknown"],text)
            self.assertIn(t["tests"]+" · "+t["unknown"],text)
            self.assertIsNone(report["route_conditions"])


if __name__=="__main__":
    unittest.main()
