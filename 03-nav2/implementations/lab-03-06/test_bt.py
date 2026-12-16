"""Đặc tả nghiệm thu LAB-03-06. Bạn viết bt.py trong cùng thư mục (dùng sim_nav.py có sẵn).
Chạy: python3 test_bt.py -v

Cần trong bt.py: Sequence, ReactiveSequence, PipelineSequence, Fallback, ReactiveFallback, RoundRobin,
RecoveryNode(retries, [chính, phục hồi]), RateController(period, clock, child), Inverter,
build_default_tree(leaf, clock, retries, replan_period), worst_case_time(...). Nút điều khiển nhận danh sách con
và có tick() / halt(); trạng thái trả về là SUCCESS / FAILURE / RUNNING (xem sim_nav.py)."""
import unittest

import bt
from sim_nav import SUCCESS, FAILURE, RUNNING, World, actions, run



class SequenceTests(unittest.TestCase):
    def test_all_success(self):
        w = World()
        t = bt.Sequence([w.leaf("a"), w.leaf("b"), w.leaf("c")])
        self.assertEqual(t.tick(), SUCCESS)
        self.assertEqual(actions(w), ["a", "b", "c"])

    def test_stops_at_failure(self):
        w = World({"b": [FAILURE]})
        t = bt.Sequence([w.leaf("a"), w.leaf("b"), w.leaf("c")])
        self.assertEqual(t.tick(), FAILURE)
        self.assertEqual(actions(w), ["a", "b"])

    def test_remembers_progress_while_running(self):
        w = World(durations={"b": 3})
        t = bt.Sequence([w.leaf("a"), w.leaf("b"), w.leaf("c")])
        self.assertEqual([t.tick() for _ in range(3)], [RUNNING, RUNNING, SUCCESS])
        self.assertEqual(actions(w), ["a", "b", "c"])          # a chỉ chạy một lần

    def test_restarts_after_completion(self):
        w = World()
        t = bt.Sequence([w.leaf("a"), w.leaf("b")])
        t.tick()
        t.tick()
        self.assertEqual(actions(w), ["a", "b", "a", "b"])


class ReactiveSequenceTests(unittest.TestCase):
    def test_rechecks_condition_each_tick_and_halts(self):
        w = World({"cond": [SUCCESS, SUCCESS, FAILURE]}, {"act": 10})
        t = bt.ReactiveSequence([w.leaf("cond"), w.leaf("act")])
        self.assertEqual([t.tick(), t.tick()], [RUNNING, RUNNING])
        self.assertEqual(t.tick(), FAILURE)                    # điều kiện thất bại → ngắt hành động
        self.assertIn("halt:act", w.log)
        self.assertEqual(actions(w).count("cond"), 3)
        self.assertEqual(actions(w).count("act"), 1)


class PipelineTests(unittest.TestCase):
    def test_reticks_earlier_children(self):
        w = World(durations={"plan": 3, "follow": 6})
        t = bt.PipelineSequence([w.leaf("plan"), w.leaf("follow")])
        s = [t.tick() for _ in range(6)]
        self.assertEqual(s[-1], SUCCESS)
        self.assertEqual(s[:-1], [RUNNING] * 5)
        # "follow" được tick ngay từ tick đầu dù "plan" còn RUNNING: cả hai chạy song song
        self.assertEqual(actions(w)[:2], ["plan", "follow"])

    def test_failure_halts_all(self):
        w = World({"plan": [FAILURE]}, {"follow": 5})
        t = bt.PipelineSequence([w.leaf("follow"), w.leaf("plan")])
        self.assertEqual(t.tick(), FAILURE)
        self.assertIn("halt:follow", w.log)


class FallbackTests(unittest.TestCase):
    def test_first_success(self):
        w = World({"a": [FAILURE]})
        t = bt.Fallback([w.leaf("a"), w.leaf("b"), w.leaf("c")])
        self.assertEqual(t.tick(), SUCCESS)
        self.assertEqual(actions(w), ["a", "b"])

    def test_all_fail(self):
        w = World({"a": [FAILURE], "b": [FAILURE]})
        t = bt.Fallback([w.leaf("a"), w.leaf("b")])
        self.assertEqual(t.tick(), FAILURE)

    def test_reactive_fallback_preempts_lower_priority(self):
        w = World({"high": [FAILURE, SUCCESS]}, {"low": 10})
        t = bt.ReactiveFallback([w.leaf("high"), w.leaf("low")])
        self.assertEqual(t.tick(), RUNNING)                    # high thất bại → chạy low
        self.assertEqual(t.tick(), SUCCESS)                    # high thành công → ngắt low
        self.assertIn("halt:low", w.log)


class RoundRobinTests(unittest.TestCase):
    def test_rotates_on_success(self):
        w = World()
        t = bt.RoundRobin([w.leaf("a"), w.leaf("b"), w.leaf("c")])
        for _ in range(5):
            self.assertEqual(t.tick(), SUCCESS)
        self.assertEqual(actions(w), ["a", "b", "c", "a", "b"])

    def test_failure_moves_on_in_same_tick(self):
        w = World({"a": [FAILURE]})
        t = bt.RoundRobin([w.leaf("a"), w.leaf("b")])
        self.assertEqual(t.tick(), SUCCESS)
        self.assertEqual(actions(w), ["a", "b"])

    def test_all_fail(self):
        w = World({"a": [FAILURE], "b": [FAILURE]})
        t = bt.RoundRobin([w.leaf("a"), w.leaf("b")])
        self.assertEqual(t.tick(), FAILURE)
        self.assertEqual(actions(w), ["a", "b"])


class RecoveryTests(unittest.TestCase):
    def test_main_runs_n_plus_1_recovery_n(self):
        for n in (0, 1, 3, 6):
            w = World({"main": [FAILURE]})
            t = bt.RecoveryNode(n, [w.leaf("main"), w.leaf("rec")])
            self.assertEqual(t.tick(), FAILURE)
            a = actions(w)
            self.assertEqual((a.count("main"), a.count("rec")), (n + 1, n), msg=f"n={n}")

    def test_success_after_retries(self):
        w = World({"main": [FAILURE, FAILURE, SUCCESS]})
        t = bt.RecoveryNode(5, [w.leaf("main"), w.leaf("rec")])
        self.assertEqual(t.tick(), SUCCESS)
        self.assertEqual(actions(w), ["main", "rec", "main", "rec", "main"])

    def test_recovery_failure_fails_node(self):
        w = World({"main": [FAILURE], "rec": [FAILURE]})
        t = bt.RecoveryNode(3, [w.leaf("main"), w.leaf("rec")])
        self.assertEqual(t.tick(), FAILURE)
        self.assertEqual(actions(w), ["main", "rec"])

    def test_counter_resets_between_runs(self):
        w = World({"main": [FAILURE, FAILURE, FAILURE, FAILURE]})
        t = bt.RecoveryNode(1, [w.leaf("main"), w.leaf("rec")])
        self.assertEqual(t.tick(), FAILURE)
        self.assertEqual(t.tick(), FAILURE)
        self.assertEqual(actions(w).count("main"), 4)

    def test_running_child(self):
        w = World({"main": [FAILURE, SUCCESS]}, {"main": 2})
        t = bt.RecoveryNode(1, [w.leaf("main"), w.leaf("rec")])
        r = []
        while not r or r[-1] == RUNNING:
            r.append(t.tick())
        self.assertEqual(r[-1], SUCCESS)
        self.assertEqual(actions(w), ["main", "rec", "main"])


class RateAndInverter(unittest.TestCase):
    def test_rate_controller(self):
        w = World(durations={"plan": 1})
        child = w.leaf("plan")
        t = bt.RateController(1.0, w.clock, child)
        calls = []
        for k in range(25):
            w.clock.t = k * 0.1
            calls.append(t.tick())
        a = actions(w)
        self.assertEqual(len(a), 3)                            # t = 0, 1.0, 2.0
        self.assertTrue(all(c == SUCCESS for c in calls))      # giữa các lần: trả kết quả cũ

    def test_inverter(self):
        w = World({"a": [FAILURE], "b": [SUCCESS]})
        self.assertEqual(bt.Inverter([w.leaf("a")]).tick(), SUCCESS)
        self.assertEqual(bt.Inverter([w.leaf("b")]).tick(), FAILURE)


class DefaultTree(unittest.TestCase):
    def scenario(self, outcomes=None, durations=None, retries=6, max_ticks=800):
        w = World(outcomes, durations)
        tree = bt.build_default_tree(w.leaf, w.clock, retries)
        s, k = run(tree, w, max_ticks)
        return s, k, actions(w), w

    def test_happy_path_replans_at_1hz(self):
        s, k, a, _ = self.scenario(durations={"follow_path": 25})
        self.assertEqual(s, SUCCESS)
        self.assertEqual(k, 25)
        self.assertEqual(a.count("compute_path"), 3)           # t = 0, 1.0, 2.0
        self.assertEqual(a.count("follow_path"), 1)
        self.assertEqual(a[:2], ["compute_path", "follow_path"])

    def test_planning_failure_clears_global_then_retries(self):
        s, _, a, _ = self.scenario({"compute_path": [FAILURE, SUCCESS]}, {"follow_path": 5})
        self.assertEqual(s, SUCCESS)
        self.assertEqual(a, ["compute_path", "clear_global", "compute_path", "follow_path"])

    def test_controller_failure_clears_local_then_retries(self):
        s, _, a, _ = self.scenario({"follow_path": [FAILURE, SUCCESS]}, {"follow_path": 3})
        self.assertEqual(s, SUCCESS)
        self.assertEqual(a, ["compute_path", "follow_path", "clear_local", "follow_path"])

    def test_escalation_to_recovery_round_robin(self):
        s, _, a, _ = self.scenario({"follow_path": [FAILURE, FAILURE, SUCCESS]}, {"follow_path": 3})
        self.assertEqual(s, SUCCESS)
        # follow thất bại hai lần liên tiếp → nhánh phục hồi: (clear_local, clear_global) → lập kế hoạch lại → follow
        self.assertEqual(a, ["compute_path", "follow_path", "clear_local", "follow_path",
                             "clear_local", "clear_global", "compute_path", "follow_path"])

    def test_permanent_failure_bounded(self):
        s, _, a, _ = self.scenario({"follow_path": [FAILURE]})
        self.assertEqual(s, FAILURE)
        self.assertEqual(a.count("follow_path"), 14)           # (6+1) vòng ngoài × 2 lần follow
        self.assertEqual(a.count("compute_path"), 7)
        rec = [x for x in a if x in ("spin", "wait", "backup")]
        self.assertEqual(rec, ["spin", "wait", "backup", "spin"])   # xoay vòng: seq, spin, wait, backup, seq, spin
        self.assertEqual(a.count("clear_global"), 2)

    def test_goal_update_skips_recovery_actions(self):
        # goal_updated = SUCCESS: nhánh phục hồi kết thúc ngay (không clear/spin...), nhánh chính chạy lại
        s, _, a, _ = self.scenario({"follow_path": [FAILURE, FAILURE, SUCCESS], "goal_updated": [SUCCESS]},
                                   {"follow_path": 3})
        self.assertEqual(s, SUCCESS)
        self.assertEqual(a, ["compute_path", "follow_path", "clear_local", "follow_path", "compute_path", "follow_path"])
        self.assertNotIn("spin", a)

    def test_worst_case_time(self):
        self.assertEqual(bt.worst_case_time(6, 2.0, 10.0, 14.0), 168.0)       # bài 3.6, câu hỏi 4
        self.assertEqual(bt.worst_case_time(0, 2.0, 10.0, 14.0), 12.0)
        self.assertEqual(bt.worst_case_time(1, 1, 1, 1), 5)


if __name__ == "__main__":
    unittest.main()
