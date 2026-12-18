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
