# Maya commandPort 卡死：判斷、修復、預防

## 症狀

- `netstat -ano | findstr :7001` 看到 `LISTENING`，TCP 也連得上
- 但送進去的指令**不會執行**（等 3 秒以上沒有反應）
- 想重開同一個埠 → `Socket Error ... (10048)`（位址已被自己的死 socket 佔住）
- 重開 Maya 一定好，但會丟掉未存檔

## 為什麼會這樣

Maya 的 Python commandPort 用一條處理執行緒收指令。只要有一條指令「不回來」——
`cmds.file(...open)`、對話框、`QApplication.processEvents()` 造成的巢狀事件迴圈、
無窮迴圈——那條執行緒就卡死；socket 仍綁在 process 上，所以外面看起來是正常的。

**注意**：TCP 連得上 ≠ 會執行。健康檢查一定要驗「有沒有做事」。

## 判斷（看執行，不看連線）

```powershell
mayapy docs\tools\maya_port_health.py --ports 7001,7002 --timeout 4
```

它會要 Maya 寫一個 token 檔，時間內出現才算 `ok`；否則 `WEDGED`。
最後一行 `PORT_HEALTH {...}`，主埠（清單第一個）不是 ok 就 exit 1。

## 修復（不重開 Maya）

**最好的方式：在 Maya 的 Script Editor 直接跑**

```python
import runpy
runpy.run_path(r'<repo>/docs/tools/maya_port_repair.py', run_name='__main__')
```

它用**同一個名字**（`127.0.0.1:7001`，與 `userSetup.py` 一致）close → open。
- 為什麼要同名：`userSetup.py` 建立的是 `127.0.0.1:7001`，你若用 `:7001` 去重開，
  名字不同、位址相同 → 直接 10048。
- 若關掉後立刻重開得到 10048：等 5–10 秒再試一次（舊 socket 需要時間放掉）。

**只能遠端修時**：用備用埠（7011／7002）送這支腳本去修 7001。
實測注意事項：**透過 commandPort 去 close/open commandPort，送出指令的那條埠會跟著卡死**
（等於在自己的處理執行緒裡拆自己的地基）。所以用備用埠修主埠是「一次性」的，
備用埠在該次操作後失效，等下次 Maya 啟動由 `userSetup.py` 重建。

## 預防

1. **`userSetup.py` 開兩條埠**（7001 給 MCP、7002 給驗證／檢診）：
   一條卡死時還有另一條可以進去修。
2. **跑在埠上的腳本不得阻塞**：不要 `cmds.file(...)`、不要 `processEvents()`、
   不要對話框、不要長時間迴圈。這件事由測試強制：
   `tests/test_tentacle_spring_ui.py::test_maya_scripts_avoid_port_blocking_calls`
   會用 AST 掃 `l3_smoke_ts_ui.py`、`maya_port_repair.py`，出現就 fail。
3. **重活改用 `cmds.evalDeferred(...)`**：埠立刻回覆，工作在 Maya 的 idle 執行，
   結果寫檔再讀回來——這是唯一不會卡住埠的長流程寫法。
