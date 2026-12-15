import os, tempfile, unittest, math
import urdf_check as u

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "example", "my_robot.urdf")

def write(xml):
    f = tempfile.NamedTemporaryFile("w", suffix=".urdf", delete=False); f.write(xml); f.close(); return f.name

class T(unittest.TestCase):
    def test_example_passes(self):
        e, w, i = u.check(EX, ["base_link", "lidar_link", "imu_link", "gnss_link", "camera_optical_frame"])
        self.assertEqual(e, []); self.assertTrue(any("lidar_link" in s and "0.200" in s for s in i))

    def test_lesson_0_2_numbers(self):
        # Ví dụ bài 0.2: LiDAR (0.20, 0, 0.35) trong base, base quay 90° quanh z tại (2, 3, 0) trong map
        Rb, tb = u.rpy_matrix(0, 0, math.pi / 2), [2, 3, 0]
        T = u.compose((Rb, tb), (u.rpy_matrix(0, 0, 0), [0.20, 0, 0.35]))
        p = [sum(T[0][i][k] * v for k, v in enumerate((5, 1, 0))) + T[1][i] for i in range(3)]
        for a, b in zip(p, (1.0, 8.20, 0.35)): self.assertAlmostEqual(a, b, 9)

    def test_missing_required_and_orphan(self):
        e, _, _ = u.check(EX, ["base_link", "radar_link"]); self.assertTrue(any("radar_link" in s for s in e))

    def test_two_parents_and_two_roots(self):
        p = write('<robot name="r"><link name="base_link"/><link name="a"/><link name="b"/><link name="c"/>'
                  '<joint name="j1" type="fixed"><parent link="base_link"/><child link="c"/></joint>'
                  '<joint name="j2" type="fixed"><parent link="a"/><child link="c"/></joint></robot>')
        e, _, _ = u.check(p, ["base_link"]); os.remove(p)
        self.assertTrue(any("nhiều hơn một cha" in s for s in e)); self.assertTrue(any("một gốc" in s for s in e))

    def test_cycle(self):
        p = write('<robot name="r"><link name="base_link"/><link name="a"/><link name="b"/>'
                  '<joint name="j1" type="fixed"><parent link="a"/><child link="b"/></joint>'
                  '<joint name="j2" type="fixed"><parent link="b"/><child link="a"/></joint></robot>')
        e, _, _ = u.check(p, []); os.remove(p); self.assertTrue(any("vòng" in s for s in e))

    def test_wrong_optical_rotation(self):
        p = write('<robot name="r"><link name="base_link"/><link name="camera_optical_frame"/>'
                  '<joint name="j" type="fixed"><parent link="base_link"/><child link="camera_optical_frame"/>'
                  '<origin xyz="0 0 0" rpy="0 0 0"/></joint></robot>')
        e, _, _ = u.check(p, []); os.remove(p); self.assertTrue(any("optical" in s for s in e))

    def test_bad_name_warns(self):
        p = write('<robot name="r"><link name="base_link"/><link name="LiDAR-Link"/>'
                  '<joint name="j" type="fixed"><parent link="base_link"/><child link="LiDAR-Link"/></joint></robot>')
        _, w, _ = u.check(p, []); os.remove(p); self.assertTrue(w)

if __name__ == "__main__": unittest.main()
