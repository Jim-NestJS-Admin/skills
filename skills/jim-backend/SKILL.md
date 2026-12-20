---
name: jim-backend
description: 为 Jim NestJS Admin 已有模块增加 NestJS 自定义动作、事务、迁移或接口契约。新建标准资源可用 jim-crud。
---

# Jim 后端接口

先在 `server/src/modules` 按路由前缀和权限码找同类控制器。以 `server/src/modules/purchasing/service.ts` 为例，业务规则属于服务，控制器限定访问入口。

## 选择扩展位置

- 若普通更新就能表达，查 `server/src/core/crud/base.service.ts` 和实体字段策略。仅当动作有独立权限、状态机或原子副作用时才新增接口。新增“停用”若必须独立授权，还需检查通用 update 是否能改同一字段绕过动作。
- 对照 `@CrudController` 的 api、dataScope 和 pageQuery 白名单。自定义动作显式声明 DTO、`@Perms`、操作 ID 与响应类型。权限码与菜单一起核对。不能把整个请求体传给持久化层。
- 从 `RequestContext` 取身份，沿用 `TenantRepositoryFactory` 和组织范围。在写事务中按当前版本重新验证可见性和前置状态。参照 `server/src/core/security/action-transaction.ts`，让幂等记录、业务写入和审计共用事务。外部通知写发件箱。
- 结构变化追加版本化迁移，先检查存量行、非空约束与唯一索引的租户边界。未经允许不执行数据库变更。

## 交付

用隔离测试覆盖越权、旧版本、重复提交、事务回滚。接口变动在 server 执行 `pnpm openapi:export`，在 admin 执行 `pnpm gen:api`，检查生成差异及双语提示。

## 多实例运行

默认 APP_ROLE=all。新增后台任务时明确区分 api 和 worker，检查队列、计时器、启动扫描与重试入口。Worker 不监听 HTTP，仍须通过 Redis 发布刷新事件。分离模式先核对 SHARED_FILE_ROOT 与共享数据源、签名和加密配置。迁移单独执行。跨节点验证同键并发、撤权、重复消费、故障恢复与切回单进程。
