#!/usr/bin/env python3
"""LAB-00-05: thống kê một bag rosbag2 (SQLite3 hoặc MCAP): số message, tần số, khoảng trống lớn nhất,
tính đơn điệu của header.stamp, lệch giữa header.stamp và thời gian ghi.

  python3 bag_stats.py bags/run01
"""
import sys
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

def main(path):
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=path, storage_id=''), rosbag2_py.ConverterOptions('', ''))
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    msg_cls = {n: get_message(t) for n, t in types.items()}
    st = {n: dict(count=0, t=[], stamp=[], mono=True, last=None) for n in types}
    while reader.has_next():
        topic, data, t_ns = reader.read_next(); s = st[topic]; s['count'] += 1; s['t'].append(t_ns * 1e-9)
        msg = deserialize_message(data, msg_cls[topic])
        if hasattr(msg, 'header'):
            stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9; s['stamp'].append(stamp)
            if s['last'] is not None and stamp <= s['last']: s['mono'] = False
            s['last'] = stamp
    print(f"{'topic':20s} {'type':32s} {'n':>7s} {'Hz':>8s} {'max gap ms':>11s} {'mono':>5s} {'stamp-rec ms':>13s}")
    for n, s in sorted(st.items()):
        if s['count'] < 2: print(f"{n:20s} {types[n]:32s} {s['count']:7d}"); continue
        dur = s['t'][-1] - s['t'][0]; gaps = [b - a for a, b in zip(s['t'], s['t'][1:])]
        off = (sum(a - b for a, b in zip(s['stamp'], s['t'])) / len(s['stamp']) * 1e3) if s['stamp'] else float('nan')
        print(f"{n:20s} {types[n]:32s} {s['count']:7d} {(s['count'] - 1) / dur:8.2f} {max(gaps) * 1e3:11.1f} "
              f"{('yes' if s['mono'] else 'NO') if s['stamp'] else '-':>5s} {off:13.1f}")

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
