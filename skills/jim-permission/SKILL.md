---
name: jim-permission
description: 排查 Jim NestJS Admin 看不到菜单、接口被拒、组织数据缺失或字段脱敏不一致，设计最小授权验证。
---

# Jim 权限排查

选择一个具体账号类型、租户、组织、资源和动作，记录期望与实际结果。只读定位时不改套餐、角色、账号或缓存。禁止把令牌和用户明细贴进报告。

## 按症状缩小范围

1. **菜单缺失**。核对运行时模块、菜单种子和父目录，再对照租户套餐、角色和当前组织。参考 `server/src/core/permission/permission.service.ts`、`server/src/core/permission/package-codes.spec.ts` 与 `admin/src/store/modules/permission.ts`。平台身份不代表能操作业务租户数据。
2. **菜单可见但操作被拒**。核对控制器权限码、对应按钮和 `server/src/core/permission/permission.authorizer.ts`。例如供应商列表与 `purchasing:supplier:submit` 独立授权。用户可读不等于可送审。
3. **列表为空或详情越界**。检查 `server/src/core/tenant/request-context.ts` 与 `server/src/core/permission/data-scope.scope.ts`。核对所属组织、软删除、查询条件，再查实际 SQL 范围。拒绝通过客户端 tenantId 或 orgId 扩权。
4. **列缺失或打码**。从 `server/src/core/field-perm/field-policy.ts` 追到列表、详情、导出、搜索排序和审批快照。列偏好不得恢复隐藏字段。用普通角色验证，不能只测管理员。

给出最先失败的一层、证据和最小修复。隔离环境至少对照同组织、其他组织、另一租户和权限收回后的原会话。

在一次性项目运行 `pnpm test:inspection`。按 server README 配置隔离库和浏览器。分别检查隐藏主字段、只隐藏明细、切换组织和撤权后的历史快照。导入模板与 MCP 不得重新提供已隐藏字段。 子表按 `主资源.明细名` 核对登记与有效角色，禁止配置外键和系统字段。
