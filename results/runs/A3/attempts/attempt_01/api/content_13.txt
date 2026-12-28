实现已完成并通过测试：`todo.py` 现支持 `undo`/`redo`（快照式历史，随 `tasks.json` 持久化），`add`/有效 `done`/`remove` 成功时压入 undo 栈并清空 redo 栈，`done` 对已完成任务是 no-op 不产生历史，旧版无历史字段的 `tasks.json` 兼容加载，所有写入通过同目录临时文件 + `os.replace` 原子替换。

FINAL