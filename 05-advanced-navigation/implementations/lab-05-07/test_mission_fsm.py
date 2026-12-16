"""Đặc tả nghiệm thu LAB-05-07. Bạn viết mission_fsm.py. Chạy: python3 test_mission_fsm.py -v"""
import json
import unittest

import mission_fsm as mf

WPS = [(1, 0), (2, 0), (3, 0)]
HOME = (0, 0)


def mk(**kw):
    d = dict(waypoints=WPS, home=HOME, loops=1, max_retries=2, on_fail="abort", wp_timeout=100.0)
    d.update(kw)
    return mf.Mission(**d)


def goals(actions):
    return [a[1] for a in actions if a[0] == "send_goal"]


class TestHappyPath(unittest.TestCase):
    def test_start_sends_first(self):
        m = mk()
        self.assertEqual(m.state, mf.IDLE)
        a = m.handle("start", t=0)
        self.assertEqual(m.state, mf.NAVIGATING)
        self.assertEqual(goals(a), [WPS[0]])

    def test_sequence_and_complete(self):
        m = mk()
        m.handle("start", 0)
        self.assertEqual(goals(m.handle("goal_reached", 1)), [WPS[1]])
        self.assertEqual(goals(m.handle("goal_reached", 2)), [WPS[2]])
        a = m.handle("goal_reached", 3)
        self.assertEqual(m.state, mf.COMPLETED)
        self.assertTrue(any(x[0] == "notify" for x in a))

    def test_loops(self):
        m = mk(loops=2)
        m.handle("start", 0)
        for _ in range(3):
            a = m.handle("goal_reached", 1)
        self.assertEqual(m.state, mf.NAVIGATING)
        self.assertEqual(goals(a), [WPS[0]])
        self.assertEqual(m.loop, 1)
        for _ in range(3):
            m.handle("goal_reached", 2)
        self.assertEqual(m.state, mf.COMPLETED)


class TestPauseCancelHome(unittest.TestCase):
    def test_pause_resume_resends_same_goal(self):
        m = mk()
        m.handle("start", 0)
        m.handle("goal_reached", 1)
        a = m.handle("pause", 2)
        self.assertEqual(m.state, mf.PAUSED)
        self.assertIn(("cancel_goal",), a)
        a = m.handle("resume", 3)
        self.assertEqual(m.state, mf.NAVIGATING)
        self.assertEqual(goals(a), [WPS[1]])

    def test_goal_reached_ignored_while_paused(self):
        m = mk()
        m.handle("start", 0)
        m.handle("pause", 1)
        self.assertEqual(m.handle("goal_reached", 2), [])
        self.assertEqual(m.state, mf.PAUSED)
        self.assertEqual(m.idx, 0)

    def test_cancel(self):
        m = mk()
        m.handle("start", 0)
        a = m.handle("cancel", 1)
        self.assertEqual(m.state, mf.CANCELED)
        self.assertIn(("cancel_goal",), a)
        self.assertEqual(m.handle("start", 2), [])      # trạng thái cuối: bỏ qua

    def test_go_home(self):
        m = mk()
        m.handle("start", 0)
        a = m.handle("go_home", 1)
        self.assertEqual(m.state, mf.RETURNING_HOME)
        self.assertEqual(a[0], ("cancel_goal",))
        self.assertEqual(goals(a), [HOME])
        a = m.handle("goal_reached", 5)
        self.assertEqual(m.state, mf.COMPLETED)
        self.assertTrue(m.at_home)

    def test_go_home_from_paused(self):
        m = mk()
        m.handle("start", 0)
        m.handle("pause", 1)
        m.handle("go_home", 2)
        self.assertEqual(m.state, mf.RETURNING_HOME)


class TestFailures(unittest.TestCase):
    def test_retry_with_recovery(self):
        m = mk()
        m.handle("start", 0)
        a = m.handle("goal_failed", 1)
        self.assertEqual(m.state, mf.RECOVERING)
        self.assertIn(("recover",), a)
        a = m.handle("recovery_done", 2)
        self.assertEqual(m.state, mf.NAVIGATING)
        self.assertEqual(goals(a), [WPS[0]])
        self.assertEqual(m.retries, 1)

    def test_abort_after_max_retries(self):
        m = mk(max_retries=1)
        m.handle("start", 0)
        m.handle("goal_failed", 1)
        m.handle("recovery_done", 2)
        a = m.handle("goal_failed", 3)
        self.assertEqual(m.state, mf.FAILED)
        self.assertTrue(any(x[0] == "notify" for x in a))

    def test_skip_policy_moves_on(self):
        m = mk(max_retries=0, on_fail="skip")
        m.handle("start", 0)
        a = m.handle("goal_failed", 1)
        self.assertEqual(m.state, mf.NAVIGATING)
        self.assertEqual(goals(a), [WPS[1]])
        self.assertEqual(m.skipped, [0])
        self.assertTrue(any(x[0] == "notify" for x in a))

    def test_retries_reset_on_success(self):
        m = mk()
        m.handle("start", 0)
        m.handle("goal_failed", 1)
        m.handle("recovery_done", 2)
        m.handle("goal_reached", 3)
        self.assertEqual(m.retries, 0)

    def test_timeout_triggers_failure_path(self):
        m = mk(wp_timeout=50.0)
        m.handle("start", 0)
        self.assertEqual(m.handle("tick", 10), [])
        a = m.handle("tick", 60)
        self.assertIn(("cancel_goal",), a)
        self.assertEqual(m.state, mf.RECOVERING)

    def test_return_home_failure_retries_then_fails(self):
        m = mk(max_retries=1)
        m.handle("start", 0)
        m.handle("go_home", 1)
        a = m.handle("goal_failed", 2)
        self.assertEqual(goals(a), [HOME])
        a = m.handle("goal_failed", 3)
        self.assertEqual(m.state, mf.FAILED)


class TestInvalidAndPersistence(unittest.TestCase):
    def test_invalid_events_ignored_and_logged(self):
        m = mk()
        self.assertEqual(m.handle("pause", 0), [])
        self.assertEqual(m.state, mf.IDLE)
        self.assertEqual(m.handle("recovery_done", 0), [])
        self.assertTrue(any("ignored" in str(x) for x in m.log))

    def test_roundtrip_json(self):
        m = mk(loops=3)
        m.handle("start", 0)
        m.handle("goal_reached", 1)
        s = json.dumps(m.to_dict())
        m2 = mf.Mission.from_dict(json.loads(s))
        self.assertEqual(m2.state, m.state)
        self.assertEqual((m2.idx, m2.loop, m2.loops), (m.idx, m.loop, m.loops))
        self.assertEqual([tuple(w) for w in m2.waypoints], WPS)

    def test_recover_after_restart_resends_current(self):
        m = mk()
        m.handle("start", 0)
        m.handle("goal_reached", 1)
        m2 = mf.Mission.from_dict(json.loads(json.dumps(m.to_dict())))
        a = m2.recover_after_restart(t=100)
        self.assertEqual(goals(a), [WPS[1]])
        self.assertEqual(m2.state, mf.NAVIGATING)

    def test_restart_while_paused_stays_paused(self):
        m = mk()
        m.handle("start", 0)
        m.handle("pause", 1)
        m2 = mf.Mission.from_dict(m.to_dict())
        self.assertEqual(m2.recover_after_restart(t=50), [])
        self.assertEqual(m2.state, mf.PAUSED)

    def test_restart_terminal_noop(self):
        m = mk()
        m.handle("start", 0)
        m.handle("cancel", 1)
        m2 = mf.Mission.from_dict(m.to_dict())
        self.assertEqual(m2.recover_after_restart(t=5), [])
        self.assertEqual(m2.state, mf.CANCELED)

    def test_restart_while_recovering_resumes_recovery(self):
        m = mk()
        m.handle("start", 0)
        m.handle("goal_failed", 1)
        m2 = mf.Mission.from_dict(m.to_dict())
        a = m2.recover_after_restart(t=5)
        self.assertIn(("recover",), a)


if __name__ == "__main__":
    unittest.main()
