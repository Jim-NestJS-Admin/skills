---
name: jim-workflow
description: 调整 Jim NestJS Admin 的审批设计器、节点钩子、主单派单、会签、收回和并行退回规则。已有单据接入用 jim-approval。
---

# Jim 工作流规则

先区分流程定义、已发布版本和运行中的实例。检查 `server/src/modules/workflow/service/workflow-rules.ts`、`server/src/modules/workflow/service/workflow-runtime.service.ts` 与 `admin/src/views/workflow/NodeSettings.vue`。只改设计器时也要确认服务端会拒绝伪造配置。

## 选择机制

- 同意前校验或办理后记录，先看 `server/src/modules/workflow/service/node-hooks.ts`。已有 `require-comment.v1` 和 `audit-decision.v1`。新增处理器由开发者注册唯一版本键、双语标题和 beforeApprove 或 afterDecision 阶段。设计器只选择键，禁止执行配置里的脚本。使用传入的 EntityManager，失败回滚，外部通知走发件箱。
- 表单选人从可见必填字段解析，重验候选或部门负责人。时长按服务端复算值与获权调整值判断，保存调整原因。不同表单同名字段要区分来源。
- 收回、退回先读 `server/src/modules/workflow/service/workflow-rewind.ts`。按现有规则，已办本人 10 分钟内、下一步尚未办理、相邻单人节点才可收回，保留主单修正内容。跨单层并行退回整组重审，取消旧待办、保留历史轮次。

## 回归

用 `server/test/stage6-smoke.e2e-spec.ts` 验证并发办理只有合法状态成功、旧任务失效、意见保留、通知不重复、钩子异常回滚。核对工作台和收件箱刷新后看到同一轮。
