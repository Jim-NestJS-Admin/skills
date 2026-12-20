---
name: jim-testing
description: 为 Jim NestJS Admin 的前后端或文档改动安排单测、隔离库端到端、浏览器回归与契约检查。
---

# Jim 测试与验收

先读取目标仓库 package.json 和 CI 工作流。按改动挑选专项用例，交付前执行项目要求的完整检查。对无法运行的外部服务或浏览器说明缺少的前置条件。

## 分层验证

- server 和 admin 各自运行 `pnpm lint`、`pnpm typecheck`、`pnpm format:check`、`pnpm test`、`pnpm build`。前端构建后再跑 `pnpm smoke:production`。
- 接口变动核对 server 的 `pnpm openapi:export` 差异，再从 admin 跑 `pnpm gen:api:check` 和 `pnpm gen:crud-schema:check`。导出会写文件，只读审查可在隔离副本做。
- **端到端测试会清空测试库**。先查看 `server/test/support/test-database.ts`，确认 DB_HOST 与 DB_TEST_NAME 指向本次独占、允许清空且以 _test 结尾的隔离库。不确定就跳过并说明，不凭后缀推断安全，不在同一库并行跑多套。确认后在 server 运行 `pnpm test:e2e`。
- 阅读 `admin/test/local-browser.mjs` 的 Playwright 与浏览器要求。示例在 admin 运行 `node test/supplier.browser.mjs`，覆盖中文桌面与英文窄屏。共用端口的脚本串行执行。隔离页只验证交互，真实持久化要另验。
- 开发文档仓库可用时，同步中英文，运行 `npm run check:api` 和 `npm run build`，不自动部署。

按实际执行记录命令、环境、通过数、跳过原因与待验证风险。失败要保留首个有效错误，避免仅重跑到偶然通过。

## 审批单据回归

用隔离库检查空库、不含订单示例、迁移重试、空金额筛选、改数量自动重算、越权、重复提交、驳回重提和历史不变。桌面及 390px 宽分别核对详情、审批意见、明细小计和总额。静态 audit 的结果单列，禁止代替浏览器及真实流程测试。

## 明细审批准入

核对 [领用样例](../jim-approval/references/supply.json)。隔离库实测空明细回滚、篡改金额拒绝、跨组织不可见、自审转交拒绝、驳回重提和并发终审。用两个不同幂等键验证一成一冲突，分别刷新旧稿和新稿核对小计与总额。未经授权不得执行数据写入。

## 模块交付验收

分别验证安装预览、过期摘要、依赖停用和重复安装。核对租户、套餐、组织以及字段权限。用不同申请人和审批人从菜单进入，检查驳回重提、快照、结果回写、中英文和窄屏。离线验证不可代替登录操作。经许可在专用隔离测试库设 JIM_MCP_BENCH=1 执行 stage6-smoke，记录同一对快照的调用次数、响应字节、耗时和权限拒绝，不打印业务内容。

## 隔离环境收尾

记录本轮创建的标签页、服务进程、监听端口与隔离目录。验证未授权和撤权不能统计，审批汇总限本人，工作流遇疑点停止，升级复检能识别手改文件。完成后恢复临时视口，关闭测试标签与测试服务，核实进程及端口已退出。只处理本轮创建的实例，保留用户要求保留的演示数据。

## 隔离联调

在专用测试库运行 stage6-smoke。对照两条身份应用的 userinfo，统一退出后都应为 401，后台和业务 MCP 仍可用。再单独撤销业务授权，确认原凭据和恢复中的读取均被拒绝。保留测试结果，关闭本轮启动的前后端与隔离数据服务。

### 模块生命周期回归

以采购可选依赖库存为例，依次测双模块启用、停用库存、停用采购、恢复采购、恢复库存。每次重建重启。对照 `admin/src/views/dev/codegen/PluginList.vue`，核对菜单、已授权操作、直接调用拒绝和字典选项。缺库存时仍可查看采购，声明依赖的新增操作应返回 403。验证旧角色和缓存不能绕过，恢复不扩大套餐或角色范围。另测必选依赖阻断、成环、跨模块权限和过期预览。

### 模块恢复与编排验证

核对 preview_profile、plan_composition 只读。仅在获批的隔离库反复卸载、恢复并检查菜单标识；在真实事务中验证条件跳过、权限撤销、同键并发、失败回滚、重试上限与逆序补偿。不可用真实单据测试。

### 并行编排验收

在获准的隔离库记录当前登录组织，平台账号可能没有当前组织。测试库存模块启用、停用、归档、恢复，核对菜单 ID、字典和调拨按钮权限。验证并发同键不重放、临时失败暂停、取消确认无写入、修复后只补未完成分支、永久失败逆序补偿、版本过期和原始输入变化被拒绝。核对其他组织不可见、无恢复权限不可操作。记录两侧库存与单据状态，在任务中心检查中英文及窄屏，关闭全部临时服务并清理凭据。

- 验证生成声明、已停用模块重新生成、旧摘要拒绝、可选依赖门控、归档与恢复。记录版本、并发数和不同幂等键数，核对写入次数和最终库存。迁移 1814906215549 后检查编排执行历史的重试、失败、恢复、补偿与越权隔离。不要将内存模拟耗时作为数据库性能。

### 模块与恢复验收

对独立模块记录登记前后的文件、启停时真实菜单 ID 和权限差异，重复安装确认无重复资源。同键并发验证最终只有一单且库存只变动一次，异键并发分别记录样本量、并发数、耗时及尾延迟。用第二账号验证数据范围与拒绝恢复。检查运维申请只新增 requested 历史，原办理人确认后只补未完成步骤。核对失败补偿、库存守恒，最后关闭隔离服务并检查端口。

## 发布前检查

两端构建后，在 server 用 `pnpm jim release-check .env.production` 离线检查候选配置和契约，只保留失败项名称。用获准的本机隔离服务运行 `pnpm jim benchmark 3000`，记录 8 并发、200 请求的失败数和 P50/P95/P99。另测登录后只读操作，不能把健康检查推算为业务容量。关闭本轮测试进程，核对端口，清理临时凭据。

## 隔离验收

用虚构账号验证同一恢复码并发仅一次成功、换绑后旧批次失效。用本地测试传输验证 503 后授权仍失效、双扫描仅重投一次、地址变化和次数耗尽终止。记录菜单和按钮编号，对比模块重复归档与恢复。回环基准与同机基线对照，多轮串行采样后再判断回归。

## 导入和回归

在获准的隔离库验证错误行、被遮蔽字段、越权、重复提交、跨 50 行批次、途中失败与恢复。按主键和成功数量核对断点之前无重复。使用同机同负载的原始 JSON 执行 `pnpm jim release-check .env.production --compare baseline.json current.json`。任一样本不合格或 P95 同时超过基线的 125% 和基线加 5 ms 时停止。查明原因再测，不能覆盖基线掩盖失败。

### 业务性能
仅经授权在全新隔离库运行。令 JIM_BUSINESS_BENCH=1，执行 `pnpm test:e2e test/stage6-smoke.e2e-spec.ts -t T198`，随后清除此变量。只保存 JIM_BUSINESS 后的汇总 JSON。用 compare_business 或 `pnpm jim compare-business current.json baseline.json` 核对登录、列表、审批和 MCP 的延迟、查询次数和慢查询；不要上传日志或凭证。

## 新项目复核

在新的项目目录用独立会话仅根据项目说明运行 review、impact 和 verify，记录来源版本、未执行项、契约与菜单状态。中英文普通表和虚拟表各验收一次触屏窄栏和拖动分栏，检查详情直达、更多操作、撤权和确认框失效。隔离业务基准单独执行。结束后关闭自己启动的服务，清除临时凭据。

## 失败定位与双并发

按 project 和 command 在本地单独复跑。对照 durationMs 与 reason，区分 test-timeout、timeout、output-limit、exit 和缺目录。必要时运行 `pnpm test --reporter=verbose` 对比冷启动与后续耗时。保留首次失败结果，禁止用自动重试覆盖。

在上述隔离基准上同时设置 JIM_BUSINESS_PAIRS=1，结束后清除两个开关。两份报告均须包含 pairs 或均省略。每组 5 批，每批 2 个并发请求。对比批耗时与 maxBatchQueries，不能当成单次数据。

## 分级并发与面板交互

在隔离测试库的 T198 命令中同时设置 `JIM_BUSINESS_BENCH=1`、`JIM_BUSINESS_LEVELS=1`，结束后清除两个变量。`levels` 按 1、2、5、10 并发各采集 5 批 MCP 查询。最后一档前等待 61 秒，让用户限流窗口自然到期，等待不计入延迟。分别查看 `p95Ms`、`maxQueries` 和整批 `batchP95Ms`、`maxBatchQueries`。两份报告须同档同批，`failures` 非零则对比失败。另验证跨租户撤权被拒和本人撤权后 10 个并发请求均返回 401。

在有 Playwright 和 Chrome 的环境运行 `node test/panel-actions.browser.mjs`，配合 `node test/page-matrix.browser.mjs`。前者检查 15 个专用面板的刷新、切换、搜索、空状态和权限，后者检查全部内置页面的布局。使用模拟数据，登录后的真实接口另测。

常规 CI 不生成业务模块。仅在 `jim init` 的一次性项目中先生成、登记第一版巡检，显式设置 `DB_HOST` 和 `REDIS_HOST` 为 `127.0.0.1`，提供独立端口、凭据及 `DB_TEST_NAME=inspection_demo_test`。禁止使用共享库，测试可清空数据。关闭外发和付费服务。

1. 在 server 运行 `pnpm test:inspection`。检查主子表并发写入仅一次成功、审批中禁止删除、重复删除、编号冲突回滚、按批次恢复和旧版本拒绝。用受限复核人检查列表、详情、历史、导入模板、MCP 和原授权。通过角色配置隐藏 `equipment:inspection.line` 的 `result` 后，旧快照应停止显示受限内容。
2. 浏览器验收先导出 OpenAPI 并重新生成 admin 客户端。在无 Git 副本使用 `node scripts/gen-api.mjs --source-revision REVISION`，记录实际来源版本和生成的契约摘要。为 admin 提供 Playwright 和本机 Chrome，在 server 进程设置 `JNA_BROWSER_CHANNEL=chrome`、`JIM_INSPECTION_BROWSER=1`，再执行上述专项。测试入口用真实网关、测试验证码和两个独立会话，覆盖中文桌面、英文窄屏、自审拦截、驳回、编辑重提、批准、旧快照、切组织与撤销会话。结束后移除开关。
3. 按升级步骤登记第二版并构建。保留第一版的测试库，**先不要运行自动建表测试**。仅在核准新增列迁移后，设置 `JIM_INSPECTION_UPGRADE=1`，运行 `node test/inspection-upgrade.mjs`。它在独立测试库直接验证单个迁移的 up，不登记迁移历史。检查旧值、新列为空、快照不变。开发库另按版本化迁移流程验证登记。重新生成客户端、复测并清理测试环境。

在独立库和 Redis 中临时设置 `JIM_BUSINESS_WINDOWS=1`，单独运行 `pnpm test:e2e test/stage6-smoke.e2e-spec.ts -t T229`。每个窗口连续 13 批，每批 5 次查询，窗口间等待 61 秒。核对每轮 60 次成功、5 次限流、无服务错误、撤权后 5 次拒绝和月度净增 180。分别报告成功请求 P95、单请求与整批 SQL 峰值、100 ms 以上慢查询和未释放的 QueryRunner。避免跨 UTC 月界运行。结果仅代表本机突发负载。

在已生成并登记巡检模块的一次性项目中，按后端 README 设置独立 MySQL 测试库、Redis、Playwright 和本机 Chrome。重新导出 OpenAPI 并生成客户端。在 server 同时设置 `JIM_INSPECTION_BROWSER=1`、`JIM_INSPECTION_UI=1`、`JNA_BROWSER_CHANNEL=chrome`，运行 `pnpm test:inspection`。仅开第一个开关时仍使用组件测试入口。完整模式从正式登录表单进入，验证码由专用 Redis 提供。核对双账号、中文桌面和英文窄屏、菜单、待办、驳回、重提、审批、历史深链接、切换组织和撤权后返回。结束后清除开关并关闭临时服务。

独立库中临时设置 `JIM_BUSINESS_BOUNDARY=1` 后执行 `pnpm test:e2e test/stage6-smoke.e2e-spec.ts -t T236 --disableConsoleIntercept`。仅在已授权的计费回调内控制日期。核对跨 UTC 月界两个窗口各消费最后一个额度，重试不超额，其他租户计数不变。撤权竞争中区分在途请求和撤权完成后的新请求。报告仅代表两批计费操作的观测值。

### 并行通知与授权边界

在仅本机可访问的导出项目，先构建并跑完整双语巡检。保留同一专用测试库、Redis 和 `JIM_INSPECTION_RECOVERY=1`。要复验进程中断，直接执行 `node test/inspection-recovery.mjs race`，随后执行 `node test/inspection-recovery.mjs repeat`。race 替代首次 resume，已消费过的夹具需重新生成。子进程在站内信写入但未提交时退出，再模拟投递租约提交后退出。主进程验证回滚、跨租户不可见、过期接管、两次认领和一次本机接收。测试替身不会发出外部消息。结束后移除开关并关闭专用服务。

巡检专项输出 T243。切换组织后，已有 PKCE 授权仍按签发组织和当前字段权限读取。仅替换计费月份，令牌时钟保持真实。两个月分别并发争取最后一次额度，核对重试、资源权限收回和 MCP 资格撤销后的拒绝与用量。核对请求 SQL 计数和 QueryRunner 释放。独立界面回归可在配置好 Playwright 的 admin 中执行 `node test/upgrade.browser.mjs`。

### 本机专项回归

在 server 执行 `pnpm test:local` 仅列出计划。按需选择一组或多组，例如 `pnpm test:local regular business`。结果列出实际执行、失败和跳过原因。已选组缺前提或失败时返回非零，后续组停止。请只使用隔离测试数据，将 MySQL 和 Redis 主机显式设为 `127.0.0.1`，提供专用端口、进程级凭据、不同的 `DB_NAME` 和 `DB_TEST_NAME`，后者以 `_test` 结尾。测试会写入专库。

- `regular` 跑常规 E2E，默认跳过五个专项。`business` 逐项执行 T198、T229 和 T236，包括真实限流窗口等待。
- `inspection` 仅用于按上文生成、登记并构建巡检模块的一次性导出项目。先同步前端接口并配置 Playwright，使用 `inspection` 开头的专用测试库。运行 T218、T226、双语 UI 和进程中断检查。业务 MCP 用 PKCE 授权，依次预览、请求送审、本人在原组织确认、查询状态。重试使用同一 requestId。角色、版本和授权在确认前复核。确认与本人撤权以授权行锁排序，已提交的流程保留。
- `browser` 按顺序运行 admin 下的浏览器脚本。服务由各脚本关闭。调用方负责结束专用数据库与 Redis 并清除临时凭据。入口不保存原始日志。

通知已领取但尚未发送时可在租约到期后接管。只有明确支持幂等的接收端可按同一投递键自动补发。其他渠道（含当前企业微信适配器）发送结果未知时在投递记录显示 `review`，暂停重试。人工按收件人、渠道和时间核对回执，先确认未送达再决定是否补发。旧租约回执不得改写新结果。

送审确认在写入事务中复核客户端、授权、账号、组织成员和角色。验证撤权先提交时拒绝写入，送审先提交时重试仍只有一条流程。菜单同步后按需授予 `notify:message:review`，同时要求本人消息详情权限。核对投递时区分未发出 `unsent`、明确拒绝 `rejected` 和结果未知 `review`。仅在核实回执后选择已收到、未收到并重试或停止。操作按记录版本互斥，原因与操作人随事务审计。重试前复核任务和收件权限。渠道失去去重能力时暂停自动重试。

按 `results` 逐项核对 `unit`、`passed`、`skipped`、`errors`、`elapsedMs` 和 `reason`。顶层 passed 统计成功步骤。浏览器和恢复脚本按脚本计，Vitest 按选中用例计。`unmatched` 表示未命中，`skipped` 需区分未选择、缺少前提或选中后跳过。超时或失败时停下。每步默认 600000 毫秒，可用 `JIM_LOCAL_TIMEOUT_MS` 调整。只保存汇总，不上传原始日志。

真实菜单回归与独立浏览器脚本分开执行。仅在本机临时库 jim_admin_local 和专用 Redis 完成初始引导后，核对 admin 的 18859 端口及 HTTP、WebSocket 代理归属，向测试进程显式传入 `JIM_LIVE_MENU=1` 和相同的临时配置，执行 `node test/live-menu.mjs`。按 default、platform、demo 分别核对中英文访问数，检查组织表头与平台 AI 用量边界。报告区分页面访问、真实写入与回读、模拟故障和未验证的外部服务。禁止保存验证码和登录材料。详见前后端 README。
