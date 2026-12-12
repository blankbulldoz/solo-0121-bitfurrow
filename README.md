# 词畦 Bitfurrow

在 Linux 上运行的常驻倒排索引。通过中文网页或 HTTP 装入编号集合，带着查询流量调整用页方式。数据只在本进程内存在，停止服务会清空所有词。仅在可信隔离环境使用。

## 启动与操作

```sh
docker build -t bitfurrow .
docker run --rm --memory=384m -p 127.0.0.1:8721:8721 bitfurrow
```

在浏览器打开 `http://127.0.0.1:8721/`。也可直接在 Linux 用 Python 3.12 执行 `python serve.py`，只依赖标准库。需要 Linux 匿名映射、页驻留查询和可读取的 `/proc/self/smaps_rollup`。环境变量 `FURROW_HOST` 和 `FURROW_PORT` 控制监听。示例数字按 4096 字节页给出，机器的实际页宽见现场读数。

点「装入示例词」，勾选 clay 和 reed，查交集可见编号 0。二者各有 2,048 个编号。选择 clay，切换省驻，先采样再应用当前档。应用后立即重采一次。继续查交集，再看进程匿名常驻量。对 reed 做同样的操作。用换版装入新区间，原先的查询结果保留了当时的版号，重新查询可见新版本。恢复上一档后，要恢复已有词也要逐词应用。

## 服务接口

除原图外，统一向 `/furrow/操作名` 发送 POST，内容类型 `application/json`，请求体为对象，最多 256 KiB。无参数操作传 `{}`。例子可以直接在项目目录的 Python 环境里运行。

```python
from examples import Client
c = Client('http://127.0.0.1:8721')
x = c.call('publish', name='mist', expected=0, ranges=[[1, 8], [7, 12]])
print(c.call('search', terms=['mist'], start=3, end=10))
print(c.call('verify', name='mist'))
```

|操作|输入与返回|
|---|---|
|state|实例、当前词、退役读请求、构造占位、策略和历史。词名由小写字母开头，最多 24 个小写字母、数字、横线或下划线|
|publish|name、expected、ranges。新建用 0，替换用当前版。返回版号、命中数、摘要与档位|
|remove|name、expected。返回撤下版号和未退出读请求数|
|search|terms 按顺序传词名，op 取 and、or、minus。默认交集。start、end 默认全域。limit 从 0 到 64，默认 12。返回版本、总数与前若干编号|
|rank|同一运算和窗口，另传正整数 rank，返回编号或 null|
|locate|terms、ids。逐个返回命中词名，最多 512 个编号|
|configure|epoch 传当前代，mode 为 warm 或 lean。返回新代|
|restore|epoch、target 指定当前代和要恢复的历史代|
|tune|name、expected、epoch。按当前策略处理该版，返回处理空页数|
|footprint|name，可选页窗口 first、stop，左闭右开。返回采样驻留、非空、驻留空页和未驻留非空页数|
|verify|name。重新读取全图，比对装入时的 SHA-256。读取本身会影响驻留观测|
|memory|进程号、实例标识、页宽、全图页数、进程匿名常驻与总驻留等 KiB 读数、累计缺页次数|
|journal|活动操作和最近完成操作，按完成顺序，序号按进入顺序。现场、内存和记录读取本身不记。499 表示服务端发现断流|

原图用 `GET /furrow/raw/词名`，响应头 `X-Word-Version`、`X-Word-SHA256` 标明版本和整图摘要。4xx 表示输入、名称、版次或容量冲突，503 表示系统资源暂不可用。控制请求应在同一实例内使用，实例改变时重新读取状态。并发查询没有跨请求快照承诺。详情见 PROJECT_SPEC.md。

## 有界运行示例

```sh
python examples.py raw
python examples.py tune
python load.py cluster
python load.py scatter
```

`examples.py` 每次在随机回环端口开新服务，接受上表操作名、`replace` 或 `raw`。`load.py` 默认也用新服务，传第二个参数如 `http://127.0.0.1:8721` 可连接另一个空实例，运行结束会保留这些词。每轮装 field0 至 field7、marker 和 full。cluster 把一页一个编号的等量编号集中在开头，scatter 每页放一个，marker 始终分散，full 全满。两个并发客户分别做 24 次 field0 与 marker 的交集及差集，改为省驻并逐词处理八个 field 词。一个原图下载跨过 field0 换成 edge 样本的时刻。edge 为 [7,10)、[32767,32770) 和最后一个编号。

输出为 JSON。states 中 anon 单位为 KiB，时间从装完词起按毫秒计。queries 中每一行依次为客户端起止毫秒、field0 版、命中数。p95 按每路耗时升序取向上整序位。download 给出旧版声明与实收摘要。慢客户端下载和系统调度都会改变交叠时间，请从现场记录核实。资源比较建议对独立服务进程测量，避免把客户端缓冲算到服务上。正式测试暂缓，以上入口用于运行和观察实际业务。
