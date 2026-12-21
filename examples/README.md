# 可复现交接演示 / Reproducible handoff demo

从仓库根目录运行（Python 3.8+，无第三方依赖）：

```bash
python examples/handoff_demo.py
```

演示在自动清理的临时测试项目中运行实际 Skill CLI，模拟 A、B 两个 AI 执行者：开始任务 → 更新文件 → 发现文档待更新 → 保存交接 → 恢复任务 → 校验文件 → 写入交接回执 → 发现后续变更并拒绝过期接收。不会读取真实项目、真实账号或启动 Git。

[实际运行输出 / Recorded CLI output](demo-output.txt)

The actors are labels in a disposable fixture, not live Codex/Claude/Cursor sessions. The demo checks the workflow and hashes, not business correctness or native client integration.

## V4.5 控制台 / Dashboard demo

```bash
python examples/dashboard_demo.py
python examples/dashboard_demo.py --output demo.html
```

第二条命令把真实脚本生成的虚构项目仪表盘保存到指定 HTML（不覆盖已有文件），用浏览器本地打开。也可下载仓库内的 [dashboard-preview.html](dashboard-preview.html)。示例的数据不是来自真实客户或客户端。


## V4.6 上下文与协作演示 / Context and coordination demo

```bash
python examples/context_demo.py
```

实际 CLI 在虚构临时项目中创建大量历史资料，生成有限大小上下文、验证重叠认领拒绝及独立范围可认领；打印 UTF-8 字节和粗估 Token，而非真实计费。不会访问现实项目或真实 AI 客户端。
