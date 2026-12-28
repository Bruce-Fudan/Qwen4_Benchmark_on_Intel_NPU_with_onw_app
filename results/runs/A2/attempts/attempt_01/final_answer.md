验证：手算核对各计数（CSV 有效 3 / 无效 6；shard_0 有效 8 / 无效 4 / malformed 2；shard_1 有效 8 / 无效 2 / malformed 1；shard_2 有效 7 / 无效 2 / malformed 1）→ valid 26、invalid 14、malformed 4；重复 event_id：e002、e003、e005、e022 → 26-4=22 唯一事件，去重保留项（e005 取后遇 110、e003 取 rev=2 的 200、e002 取更晚 08:05 的 150.5）均符合规则，各服务 count/error_rate/mean/最近秩 p50、p95/max 亦逐一核对一致。

FINAL