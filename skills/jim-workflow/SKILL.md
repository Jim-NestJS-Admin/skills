---
name: jim-workflow
description: 调整 Jim NestJS Admin 的审批设计器、节点钩子、主单派单、会签、收回和并行退回规则。已有单据接入用 jim-approval。
---

# Jim 工作流规则

**E2E 前置检查**　按 jim-testing 核对 DB_HOST、DB_TEST_NAME 与实际连接，须为本轮独占且明确获准清空的 `_test` 库，和业务库分离。Redis 使用独立实例或本轮独占前缀，核实清理范围，禁用外发。生产、预发布、环境不明或缺少清理授权时停在静态审查，不运行测试。

先区分流程定义、已发布版本和运行中的实例。检查 `server/src/modules/workflow/service/workflow-rules.ts`、`server/src/modules/workflow/service/workflow-runtime.service.ts` 与 `admin/src/views/workflow/NodeSettings.vue`。只改设计器时也要确认服务端会拒绝伪造配置。

## 选择机制

- 同意前校验或办理后记录，先看 `server/src/modules/workflow/service/node-hooks.ts`。已有 `require-comment.v1` 和 `audit-decision.v1`。新增处理器由开发者注册唯一版本键、双语标题和 beforeApprove 或 afterDecision 阶段。设计器只选择键，禁止执行配置里的脚本。使用传入的 EntityManager，失败回滚，外部通知走发件箱。
- 表单选人从可见必填字段解析，重验候选或部门负责人。时长按服务端复算值与获权调整值判断，保存调整原因。不同表单同名字段要区分来源。
- 收回、退回先读 `server/src/modules/workflow/service/workflow-rewind.ts`。按现有规则，已办本人 10 分钟内、下一步尚未办理、相邻单人节点才可收回，保留主单修正内容。跨单层并行退回整组重审，取消旧待办、保留历史轮次。

## 回归

用 `server/test/stage6-smoke.e2e-spec.ts` 验证并发办理只有合法状态成功、旧任务失效、意见保留、通知不重复、钩子异常回滚。核对工作台和收件箱刷新后看到同一轮。

## 审批连续性

- 设计前用本地 MCP `check_workflow`，或构建后用 `pnpm jim workflow-check flow.json`。传入 designer 和需要的 fields、delegable。检查 queues、inboxOnly、restart。离线检查不验证人员、授权和真实投递。
- 选择指定成员或角色，或签、空人停止，启用 claimPool。关闭转交、协作、超时、委托和自动跳过。认领前禁止向候选人返回单据正文。仅管理员在当前组织交接，记录原因，不转授角色，不代替审批。两个账号竞领只有一个成功，旧版本请求应冲突。验证停用、角色变更、无候选人与跨租户隔离。
- smartReview 只适用于单人直线表单流程。仅沿用原指定人员已通过、显式隐藏所有实际修改字段的连续前序节点。保留驳回节点复审。测试隐藏字段、默认可见字段和衍生值变化。
- notification 为 inbox 时只发站内信，configured 跟随已配置渠道。验证收件人隔离、失败重试、失效取消，禁止把渠道接收说成已读。只在隔离环境使用虚构身份和测试渠道。

## 调岗与通知验收

用两个组织验证调岗异常。新组织不能接管原组织任务，原组织管理员填写原因，只能选择仍有原组织审批权限的人。核对新待办、旧任务失效和并发版本冲突。网络替身验证重试与真实收件人验收要分别记录。真实发送须先确认应用、接收人、消息和授权。

## 单据读取边界

审批资料、提交历史和附件下载通过 WorkflowDocumentReader，复用参与人、字段权限和审计。状态更改、锁顺序和事务保留在 WorkflowRuntimeService。测试时覆盖无关账号访问、字段隐藏及回滚，不能只测管理员。

## 工单转派与渠道回执

演示脚本需用源仓或在创建时加 `--with-examples`。转派后复用 A 的旧版本、B 的新版本和其他租户分别办理，核对最终待办和审计。两个超时扫描与 B 办结竞争，每个到期周期至多一次有效提醒。参考 `server/examples/delivery/replay.mjs`，明确拒绝才允许重试，断连先核对。按租户、事件、尝试序号核对延迟、乱序和重复回执，分别报告尝试、接收、接受和生效数。
