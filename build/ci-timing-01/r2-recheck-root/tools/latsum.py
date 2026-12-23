import json, sys
for path in sys.argv[1:]:
    print("==", path)
    for line in open(path, encoding="utf-8"):
        m = json.loads(line)
        h = m["sealer_longest_hold"]
        print(f"t{m['tracks']} seal{m['seal_delay_s']:g} app{m['append_delay_s']:g} commit{m['commit_delay_s']:g} | wall {m['sealer_root_max_s']} sql {h.get('sqlite_seconds')} attr {m['sealer_root_attributable_max_s']} cpu {m['sealer_root_cpu_max_s']} | wwait {m['writer_root_wait_max_s']}/{m['writer_root_wait_p99_s']} | unl {m['sealer_unlocked_sync']}/{m['sealer_unlocked_verify']} lockedsync {m.get('sealer_locked_sync')} lockedverify {m.get('sealer_locked_verify')} | rej {m['rejected_blocks']} site {h.get('site')}")
