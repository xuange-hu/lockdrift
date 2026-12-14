# lockdrift

****manifest 里加了新依赖却没更新 lock,lock 里还留着早就下线的包。lockdrift 做双文件事实对账,把「声明」与「锁定」的漂移逐条钉出来。**** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd lockdrift
python -m pip install -e .
python -m lockdrift --manifest config/manifest.json --lock config/lock.json
python -m lockdrift --manifest config/manifest.json --lock config/lock.json --format json
python -m lockdrift --manifest config/manifest.json --lock config/lock.json --fail-on critical
```

第一条命令节选输出：

```text
lockdrift report
  scanned   : 3
  findings  : 4
  [critical  ] LD003 manifest.json:2 version conflict
             evidence: name=left-pad manifest=1.3.0 lock=1.2.0
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| LD001 | high | manifest declares a dependency that the lockfile does not pin |
| LD002 | medium | lockfile contains a package no longer declared in the manifest |
| LD003 | critical | manifest and lockfile disagree on the version of the same package |
| LD004 | high | locked package has no integrity hash, so tampering is undetectable |

## 设计要点

- Two inputs are read as files by audit_files, matching the CLI shape used by the rest of the batch.
- Integrity is checked on every locked package, not only those whose version matches the manifest.
- Drift is symmetric: an unlocked declaration and a residual lock entry are separate findings.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制退出码；`none` 恒为 0。

## 热点交叉

2026 热点：供应链投毒与依赖混淆都从「声明与锁定不一致」的缝隙进来。pinsentry 管引用未钉版本,lockdrift 补 manifest↔lockfile 的集合对账这一层。

## 许可

MIT — xuange-hu
