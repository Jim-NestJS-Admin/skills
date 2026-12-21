---
name: jim-project
description: 在 Jim NestJS Admin 中把业务需求拆成可验收的开发步骤，选择模块、检查版本、初始化项目或评估交付和升级。
---

# Jim 项目初始化

生产、预发布或身份未核实的环境只做脱敏只读检查。遇到生成写入、导入演示数据、开启调试、运行 E2E 或压测的请求，先说明拒绝原因，引导到独立开发或测试副本。不得绕过审批。核对部署目标、账号、库、缓存、外发和清理范围后再调用开发工具。

接到完整业务需求时，先按[从需求到验收](references/delivery.md)核对环境、业务规则与验收标准，按阶段选择技能。单个问题直接读相应小节，避免一次加载所有技能。

先定位同级的 `server`、`admin` 和各自的项目约定。检查 `server/package.json` 的 jim 脚本与 `server/src/scripts/jim.ts`。若当前版本缺少命令，说明分支差异，别切换分支或直接调用陌生的全局同名工具。

## 从模板创建新项目

在 server 目录确认依赖已按锁文件安装，构建后执行只读检查。已有业务项目要改模块时跳过 init，先调查迁移、菜单和未结束的审批实例。

```sh
pnpm build
pnpm jim doctor
pnpm jim init ../demo --modules supplier,member
```

- doctor 默认离线检查工具、依赖、环境和接口摘要。需要模块诊断时传规格及 --grants、--evidence。显式 --live 限本机 development 回环 IP，仅查询 MySQL 迁移记录和 Redis PING，不执行迁移或写数据。核对两个仓库提交及 git status，包括未跟踪文件。模板从 Git 索引读取，别替用户暂存改动。
- 预览应含 supplier、member 和自动加入的 cms。order 单独选择。省略模块列表会关闭这四个可选模块，源码、全量类型和公共迁移仍保留。
- 只要求预览就返回版本、启用模块、依赖和目标目录。获准实际创建后，对同一命令追加 `--apply`。父目录必须存在，目标须全新。失败后检查残留，不删除已有目录重试。
- 核对新目录的 `jim-project.json`、`server/src/examples.ts` 与两个项目锁文件。检查没有复制环境凭据和 Git 历史。后续配置独立数据库、菜单和初始化账号需另行授权。

## 生成后自检

在 server 执行 `node dist/scripts/jim.js audit spec.json --approval --grants grants.json`。grants 文件只包含已授权的权限码数组。未提供时 package 为 null，命令退出非零。检查新项目选中的示例模块，空库迁移后再执行一次，确认可重试。

可选 evidence（CLI 用 `--evidence evidence.json`）只传同一租户的 migrations 迁移类名、components 菜单组件键、permissions 申请人权限码、publishedSources 已发布单据来源四个字符串数组。未提供时 runtime 为 null，勿把静态结果当成运行验收。拒绝提交真实授权材料。

## 检查模块依赖

先运行 `node dist/scripts/jim.js modules member` 或 module_dependencies。核对 requested、added、order，会员依赖 CMS。初始化预览的 dependencies 列出自动加入的依赖。检查新项目有无未授权的可选模块，按 START.md 用本地指南和 doctor 核对。后端导出 OpenAPI 后先核实契约与 Git 提交号，再生成前端客户端。新仓库只有 git init 时缺少来源版本，不可使用虚构哈希。

## 接管旧模块

先查手工导入、路由及迁移。只对无别名、独立静态行的生成模块用 preview_install 的 adopt 或 `pnpm jim install spec.json --adopt`。核对 6 份文件，遇条件导入、别名、其他引用或摘要变化即停下复核。optional 仅排序已启用依赖，缺失时报告 available=false。服务按 Nest 可选注入处理缺失，不能靠前端隐藏越过鉴权。

### 裁剪、归档和编排

- 在 server 运行 `pnpm jim profile`，再用完整保留列表 `pnpm jim profile member,file` 或 `none` 预览。开发 MCP 用 preview_profile。核对 added、disabled 和 digest，经确认后在相同 CLI 命令追加 --apply 摘要。保留内部存储和迁移。裁剪文件接口会影响上传。
- 生成模块先 --disable，再 --uninstall，每步重新预览。卸载写归档标记，批准后迁移、重建、menus:local，复查旧菜单 ID 及角色。恢复用原规格重新 install 和同步菜单。
- `pnpm jim compose plan.json` 和 plan_composition 只检查计划。例如 `{"name":"receive","mode":"saga","steps":[{"action":"purchase.post","compensate":"purchase.reverse"},{"action":"stock.add","compensate":"stock.remove","retries":1,"timeoutMs":5000,"when":{"field":"approved","equals":true}}]}`。条件仅对当前步骤生效。整单授权与已审批状态在宿主内复核。atomic 同库模式不写 compensate。
- 可信宿主导入 `server/src/core/composition/composition.module.ts` 的 CompositionModule，在已验证的 system 上下文注入 CompositionRunner，按 `run(plan, key, input, actions, command)` 执行。actions 为代码注册的 Map，每项 permission 和 execute({manager,input,key,signal})。领域服务仅使用当前事务和数据权限，不发外部消息。禁止将 plan 或 actions 暴露给业务 MCP 或浏览器。临时错误抛 RetryStep，paused 后用原键原输入 resume 或 cancel。优先实测重复请求、越权、断点及补偿。

### 模块发现与启停

先运行 `pnpm jim discover` 或调用 discover_modules，只读核对 `server/src/scripts/plugin-discovery.ts`。以生成的菜单为入口，同目录同名 .plugin.json 可声明 version 1、requires、optional、gates 和 dictionaries。规则见 `server/src/core/plugin-contract.ts`。离线发现不证明已上线。首次安装或接口变化后，先在 server 执行 `pnpm openapi:export`，再在相邻 admin 执行 `pnpm gen:api`，确认生成页调用的操作已登记。必选依赖先登记、先启用。可选依赖只影响声明的按钮。预览核对 blockedPermissions、下游影响和最新摘要。生成、应用登记、迁移、同步菜单及授权逐项确认。重建重启后在代码生成的模块清单复核，避免把独立注册模块重复登记。

### 多模块声明与交付

- 先构建 server。新项目检查生成器自动输出的声明，旧模块缺声明时才将经核对的完整 ModuleSpec 放入 `src/modules/<moduleName>/<businessName>.jim.json` 的 `spec`，同级 `state` 取 enabled、disabled、archived。保留菜单和可选依赖声明。缺少文件不触发卸载，归档须先单独停用并确认依赖方。
- `pnpm jim sync` 整批预览。列出 events、files、blockedAdded、blockedRemoved、字典和权限。征得确认后用 `pnpm jim sync --apply DIGEST`，摘要变化则重新预览。运行 `pnpm jim sync --check` 和 `pnpm jim doctor`，明确报告 module.sync。生成、登记、重建、迁移、菜单同步、授权、重启和实测分开记录。

- 声明变更先执行 `pnpm jim sync --module warehouse/balance --state disabled`。分开报告 changedModules 和 dependents。确认后对同一命令传 --apply DIGEST 只写声明。重新预览整批，用新的摘要登记。旧摘要不得重用，停用同步后才归档。
- 单模块配置用 `pnpm jim compose plan.json --policy policy.json`，在服务端以固定的 modulePlan(scope, required, config) 重新检查。恢复器也要执行同样检查。不得由模型决定必经步骤。

### 安装与本机验证

构建后先运行 `pnpm jim delivery`。核对 changes、affected、blocked 和 files。undeclared 仅说明旧模块缺声明，不得自动删除或接管。获准后用 `pnpm jim delivery --apply <digest>` 登记，重新读取摘要。只在明确获准的本机开发库执行 `pnpm jim delivery --local <新摘要>`，这一步会编译、执行待办迁移和同步菜单。重新生成契约和 CRUD 元数据，重启后验证实际菜单和按钮。静态检查通过不能代替这些证据。

## 初始化与回退的边界

- 先运行 `pnpm jim readiness`。新目录需要随机配置时预览 `pnpm jim init ../new-app --setup`。获准后加 --apply。仅检查配置文件是否生成，禁止读取或转发密码。使用独立 Compose 项目、卷和端口，不自动执行迁移。
- 比较规格可加 `--from 1.0.0 --to 1.1.0`。minimumBump 为最低正式版本增幅。出现 review_schema_first 先核查备份、旧代码兼容性和向前修复方案。
- 只有干净开发分支单模块独立提交可用 `pnpm jim rollback <完整HEAD>`，admin 加 --admin。逐项核对文件和摘要，写入另需授权。追加 --apply 与摘要只产生工作区补丁。迁移、跨模块或合并提交停下人工处理。

## 核对装配

`pnpm jim readiness --check` 返回非零时读取 blockers。assembly.state 为 drift 时只预览 jim sync，核对受影响模块和依赖。invalid 时先检查项目并列目录、声明和依赖环。aligned 后仍要在获准环境重建、同步菜单和重启。停用、归档、恢复时各核对路由、按钮、权限和模块字典。

## 模块复审

对临时模块记录启用、停用、两次归档和恢复，每次应用声明后构建、重启并核对路由、菜单及按钮 ID、权限和字典。重复归档应无登记变动。按需独立验证内置 profile，会员依赖 CMS。内部存储可继续被调用，不能据此判断文件管理入口已开放。

### 升级底座
先核对 server 和 admin 内目标提交已拉取。执行 `pnpm jim upgrade-check origin/main origin/main`，依次核对 dirty、conflicts、overlap 和 migrations，遇缺失共同祖先或历史迁移变化先停止。它不运行迁移。备份和隔离演练通过后单独确认实际升级。

### 单机交付与 Docker

生产镜像要求显式 `NODE_ENV=production`。部署预检出现 `RUNTIME_ACCOUNT_PERMISSIONS` 时仅核对非敏感脚本的 0644 权限。1Panel 路径编排先核对父目录、项目标签和数据卷，迁移容器正常退出时可能显示部分启动。跨机部署核对各角色的 `SHARED_VOLUME_ID` 与挂载根目录的 `.jim-volume`。

部署前确认 `jim_runtime` 与 `jim_app` 分离。已有 MySQL 卷不会重跑初始化脚本，先用旧配置备份并确认账号升级方案。1Panel 在目标 Linux 主机预构建前后端，再运行 `node deploy/stack/panel.mjs`。仅交付保留占位符的路径编排，不传展开的密码，不将生成文件或私钥提交到仓库。

开发依赖用 `server/deploy/docker-compose.yml`，完整栈用 `server/deploy/stack/docker-compose.yml`。核对前后端提交、镜像标签、TLS 与私有卷。先用 pnpm jim deployment 或 inspect_deployment 检查输入，禁止把部署配置或私钥发给助手。默认 all，启用 split 前先把 JIM_ROLE 设为 api。仅空库初始化，首次改密后退役两份初始密码并改为 upgrade。升级要独立确认目标、迁移、备份和回退策略。1Panel 通过路径编排时复核相对路径、项目名与代理网络。

1Panel 在实际主机运行 `node deploy/stack/panel.mjs --status`。核对迁移、API 和前端的镜像 ID 与发布记录。遇到 `PANEL_IMAGE` 时保持摘流，检查同标签重建、镜像缺失或容器仍使用旧版。只在隔离环境用不同构建演练升级与兼容回退。

恢复前先停写，按同一租户和存储范围独立采集元数据、对象、用量、任务、业务标记及有序迁移。在开发副本用 `pnpm jim reconcile manifest.json` 比对脱敏清单。出现 `different` 或 `insufficient` 先保留副本排查，不自动补写、清理孤立对象或切换流量。
