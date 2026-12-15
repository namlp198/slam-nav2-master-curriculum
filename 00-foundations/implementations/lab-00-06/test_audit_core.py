import unittest, audit_core as a

def make(n=50, hz=10.0, lat=0.01, frame="lidar_link", stamp_offset=0.0, jitter=0.0):
    out = []
    for k in range(n):
        t = 100.0 + k / hz + (jitter if k % 2 else 0.0)
        out.append((t, t - lat + stamp_offset, frame))
    return out

def codes(res): return {c for _, c, _ in res[0]}

class T(unittest.TestCase):
    def test_good(self): self.assertEqual(a.analyze(make(), 10.0, "lidar_link")[0], [])
    def test_no_data(self): self.assertIn("NO_DATA", codes(a.analyze([], 10.0, "lidar_link")))
    def test_rate(self): self.assertIn("RATE", codes(a.analyze(make(hz=3.0), 10.0, "lidar_link")))
    def test_frame(self): self.assertIn("FRAME_ID", codes(a.analyze(make(frame="laser"), 10.0, "lidar_link")))
    def test_stamp_old(self): self.assertIn("STAMP_OLD", codes(a.analyze(make(stamp_offset=-0.5), 10.0, "lidar_link")))
    def test_stamp_future(self): self.assertIn("STAMP_FUTURE", codes(a.analyze(make(stamp_offset=2.0), 10.0, "lidar_link")))
    def test_stamp_zero(self):
        s = [(t, 0.0, f) for t, _, f in make()]; self.assertIn("STAMP_ZERO", codes(a.analyze(s, 10.0, "lidar_link")))
    def test_nonmonotonic(self):
        s = make(); s[10] = (s[10][0], s[9][1] - 0.2, s[10][2]); self.assertIn("STAMP_NONMONOTONIC", codes(a.analyze(s, 10.0, "lidar_link")))
    def test_jitter(self): self.assertIn("JITTER", codes(a.analyze(make(jitter=0.06), 10.0, "lidar_link")))
    def test_qos_compat(self):
        self.assertFalse(a.compat("best_effort", "reliable")[0]); self.assertTrue(a.compat("reliable", "best_effort")[0])
        self.assertFalse(a.compat("reliable", "reliable", "volatile", "transient_local")[0])
        self.assertTrue(a.compat("reliable", "reliable", "transient_local", "volatile")[0])

if __name__ == "__main__": unittest.main()
