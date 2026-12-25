# lockdrift


[![ci](https://github.com/xuange-hu/lockdrift/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/lockdrift/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/lockdrift/releases/tag/v1)

**manifest 里加了新依赖却没更新 lock,lock 里还留着早就下线的包。lockdrift 做双文件事实对账,把「声明」与「锁定」的漂移逐条钉出来。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd lockdrift
python -m pip install "lockdrift @ git+https://github.com/xuange-hu/lockdrift@v1"
python -m lockdrift --manifest config/manifest.json --lock config/lock.json
python -m lockdrift --manifest config/manifest.json --lock config/lock.json --format json
python -m lockdrift --manifest config/manifest.json --lock config/lock.json --fail-on critical
```

第一条命令输出：

```text
lockdrift report
  scanned   : 3
  findings  : 4
  [critical] LD003 manifest.json:1 version conflict
             evidence: name=left-pad manifest=1.3.0 lock=1.2.0
  [high    ] LD004 lock.json:2 locked package without integrity
             evidence: name=requests integrity missing
  [high    ] LD001 manifest.json:2 dependency missing from lock
             evidence: name=new-lib requested=2.0.0 lock=missing
  [medium  ] LD002 lock.json:1 residual locked package
             evidence: name=old-dep version=4.0.0 manifest=missing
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
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：供应链投毒与依赖混淆都从「声明与锁定不一致」的缝隙进来。pinsentry 管引用未钉版本,lockdrift 补 manifest↔lockfile 的集合对账这一层。

## 许可

MIT — xuange-hu
