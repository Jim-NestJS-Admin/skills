# Jim NestJS Admin Skills

**Jim NestJS Admin v1.1.0** · [四仓配套版本](https://jim-nestjs-admin.github.io/doc/changelog/releases.html) · [Compatible versions](https://jim-nestjs-admin.github.io/doc/en/changelog/releases.html)

首次登录后跟着[设备管理教程](https://jim-nestjs-admin.github.io/doc/quick/assistant.html)练习。只验证最小导出时选用 `jim-crud` 的[资料条目](skills/jim-crud/references/resource.json)。可移除的演示脚本按需用 `jim init --with-examples` 导出。

部署任务从 `jim-project` 进入，用 `jim-testing` 区分配置、镜像运行和恢复演练。参阅 [Docker 与 1Panel](https://jim-nestjs-admin.github.io/doc/deployment/panel.html)。 `pnpm jim deployment` 和开发 MCP 只做静态检查。按[交付指南](skills/jim-project/references/delivery.md)单独验证卷归属、实际挂载和迁移结果。

[English](README.en.md) · [MIT 许可证](LICENSE)

给使用 Jim NestJS Admin 开发业务的 AI 助手提供项目约定、源码入口和验收步骤。首次使用从只读预览开始。

## 第一个设备页面

按 [AI 开发入门](https://jim-nestjs-admin.github.io/doc/ai-development/intro.html) 安装 `jim-project`、`jim-crud`、`jim-permission`。核对加载路径，连接[离线开发 MCP](https://jim-nestjs-admin.github.io/doc/dev-mcp/connect.html)，再按[设备管理实战](https://jim-nestjs-admin.github.io/doc/quick/assistant.html)完成预览、登记和验收。下方另一个案例包含审批。

## 开发业务插件

打开[插件开发指南](skills/jim-crud/references/plugin.zh.md)，在已构建的 `server` 用 `pnpm jim plugin create fulfillment ./my-plugin` 获取订单脚手架。也可从代码生成器导出 `plugin.json`。在开发 MCP 中调用 `read_guide` 的 `plugin` 主题与 `inspect_plugin`，仅提供去掉脚本和文件引用的公开声明。离线签发和[后台安装](https://jim-nestjs-admin.github.io/doc/modules/plugins.html)由授权人员执行。

## 预览独立 CRUD 模块

在配套后端运行 `pnpm jim module --help`。用 [履约订单规格](skills/jim-crud/references/module.json) 调用 `inspect_module`，检查 `module.name` 为 `fulfillment-order`。按[整模块指南](skills/jim-crud/references/module.zh.md)验证共享 MySQL 和 Redis 下的读写、授权、部署和重启。仅拆出无副作用的计算时用下一节。

## 预览独立计算服务

在配套后端运行 `pnpm jim service --help`。若没有该命令，先核对源码版本。用 [包裹规格](skills/jim-crud/references/service.json) 调用开发 MCP 的 `inspect_module`，检查 `service.name` 为 `warehouse-parcel`。按[服务指南](skills/jim-crud/references/service.zh.md)确认权限和计算实例，再由运维修改配置、重启主站。默认仍在单体内运行。

## 对照 Token 用量

[查看批次格式和控制条件](https://jim-nestjs-admin.github.io/doc/ai-development/usage.html#experiment)。用 `node --test tests/usage.test.mjs` 执行合成测试，用 `node tools/usage.mjs sample.json` 汇总一批脱敏后的四组用量。使用 Node 22，无额外依赖，不调用模型。原始导出和配置密钥均应留在仓库外。

## 安装到当前项目

下方两项技能用于可选的供应商练习。只做设备教程时跳过本节。

准备好 Node.js 和 Git，进入同时包含 server 和 admin 的工作目录。用 [Skills CLI](https://github.com/vercel-labs/skills) 直接查看公开仓库中的技能，再为当前 Codex 项目安装两项技能。

```sh
npx skills@1.11.0 add Jim-NestJS-Admin/skills --list
npx skills@1.11.0 add Jim-NestJS-Admin/skills --skill jim-crud jim-approval --agent codex --copy
```

总目录安装后，从 `server` 运行 `pnpm jim plan ../.agents/skills/jim-crud/references/inspection.json --approval`。只使用后端自带版本时把 `../.agents/` 改为 `.agents/`。先在开发副本构建后端，并确认所选示例与当前技能来自同一目录。

已有本地副本时，可以用本地路径替换 `Jim-NestJS-Admin/skills`。如果 server 下已有同名技能，先比对并保留一个来源，避免使用旧版。复制安装后，更新仓库不会自动更新项目副本，需重新安装。安装技能不会自动启动 MCP、创建数据库或授予写权限。

## 试一次供应商准入

在 AI 客户端打开项目后，分两次提问。

> 使用 $jim-crud 检查当前项目是否已有供应商模块。普通用户的联系电话需要脱敏，只给出变更预览，不写文件。

> 使用 $jim-approval 检查供应商送审。只让名称进入审批快照，说明如何阻止旧版本重复送审，并列出测试。

预期先识别已有的 `purchasing/supplier`，避开覆盖定制代码。然后区分详情权限、送审权限与发起流程权限。若当前版本缺少示例，先核对分支。可在已构建的 server 目录运行 `pnpm jim plan supplier --approval` 对照计划。

## 按任务选择

| 技能 | 示例需求 |
| --- | --- |
| [jim-project](skills/jim-project/SKILL.md) | 规划一个只启用会员和供应商的项目，只预览，不写入。 |
| [jim-crud](skills/jim-crud/SKILL.md) | 为供应商生成模块计划，说明权限和冲突，先别写入。 |
| [jim-backend](skills/jim-backend/SKILL.md) | 给供应商增加一个停用动作，先检查有没有可复用的更新能力。 |
| [jim-frontend](skills/jim-frontend/SKILL.md) | 调整供应商列表的筛选与详情，保持窄屏和英文可用。 |
| [jim-permission](skills/jim-permission/SKILL.md) | 排查为什么普通用户能看到供应商菜单，却查询不到记录。 |
| [jim-approval](skills/jim-approval/SKILL.md) | 给已有供应商接入审批，只有名称能进入快照，先列出改动。 |
| [jim-workflow](skills/jim-workflow/SKILL.md) | 检查同意必须填意见的节点配置，并设计回滚测试。 |
| [jim-cms](skills/jim-cms/SKILL.md) | 设计两个网站共用 FAQ 模型、各自维护中英文内容的方案。 |
| [jim-member](skills/jim-member/SKILL.md) | 为会员应用退出后网站会话仍有效设计隔离测试。 |
| [jim-mcp](skills/jim-mcp/SKILL.md) | 检查本地代码生成工具能否预览供应商模块，禁止写入。 |
| [jim-testing](skills/jim-testing/SKILL.md) | 给供应商送审改动制定回归方案，先列出哪些测试会写数据。 |
| [jim-security](skills/jim-security/SKILL.md) | 只读检查供应商电话会不会出现在导出、日志或审批快照中。 |
| [jim-code-review](skills/jim-code-review/SKILL.md) | 只审查当前分支和 main 的差异，优先找权限与升级风险。 |

## 适用版本与维护

源码对照版本为 [server 35ce4b7](https://github.com/Jim-NestJS-Admin/server/commit/35ce4b7e172c90ba4fcaff571c2d7be3efb51183) · [admin 7ae61cc](https://github.com/Jim-NestJS-Admin/admin/commit/7ae61cc5f5c74d521edc49f69976458c7f965c58)。分支功能在合并前可能尚未进入主线。每项技能可单独安装，正文使用中文。已实测 CLI 本地发现与 Codex 项目级复制，其他客户端需单独验收。

维护者可在具备 Python 3 和 PyYAML 的环境运行 `python tests/check.py`。若相邻目录有对应版本的 server 和 admin，再运行 `python tests/check.py --workspace ..` 检查引用的源码入口。这些检查不访问数据库、不验证外部模型生成质量。

基础校验包含相对链接、JSON 示例和 E2E 安全前置条件。可信开发副本在 server 构建后，从本仓运行 `python tests/check.py --workspace .. --cli`，核对命令帮助、双语指南一致性和两种安装路径的只读预览。CI 固定前后端版本，更新配套指南时同步版本号。

## 验收带明细的领用单

从 [物资领用示例](skills/jim-approval/references/supply.json) 开始。让 $jim-crud 预览主子表，$jim-approval 核对禁止自审和金额回写，$jim-mcp 用 project_doctor 列出缺失证据。CLI 的 --live 仅用于本机开发环境。

升级已有模块时先看 jim-crud 的 plan_upgrade 和文件复检。通过 jim-mcp 查询本人可见统计或配置有条件的送审复核。jim-testing 覆盖隔离环境退出检查。

### 模块生命周期与事务

先用 jim-project 核对保留列表和归档影响。jim-mcp 使用开发工具 `discover_modules`、`preview_profile`、`preview_install` 和 `plan_composition` 只读预览。用 jim-testing 在授权隔离库检查权限、同键重放、回滚和恢复。业务写入由可信后台任务执行。

### 多模块一起交付

在 server 构建后，用开发 MCP 的 `preview_module_sync` 或 `pnpm jim sync` 查看 `*.jim.json` 声明引起的登记、字典及权限变化。确认后用 CLI 应用摘要，再运行 `pnpm jim sync --check`。用 `plan_composition` 预检调拨的并行批次，在「任务中心 → 编排监控」核对暂停和恢复。保留每个分支的实测结果，勿把离线预览算作业务验收。

新模块预览包含 `.jim.json`。对目标状态先用 `preview_module_sync` 检查直接变更和依赖方。声明保存、整批登记和上线分别核对。用 `plan_composition` 的 `policy` 验证模块必经步骤，并核对编排监控中的恢复历史。

### 安装前先诊断

使用开发 MCP 的 `diagnose_delivery` 或 server 的 `pnpm jim delivery` 找到环境、契约和登记缺项。让开发者核对摘要，再分别确认源码登记和本机迁移。编排运维只能申请恢复，验收时核对本人恢复与跨账号拒绝。

## 从接入到验收

首次连接开发 MCP 先调用 `inspect_readiness`，离线等价命令是 server 构建后的 `pnpm jim readiness`。按 blockers 排查，再执行 inspect_module、preview_spec 和人工差异审查。项目初始化和源码回退见 jim-project，双因素与 SSO 见 jim-security，构建与回环基准见 jim-testing。

模块接入先读 `inspect_readiness` 的 `assembly` 或在 server 运行 `pnpm jim readiness --check`。登记差异交给 jim-project，认证器恢复与退出回调交给 jim-security，运行验证见 jim-testing。

## 批量新增与回归检查

按 jim-crud 准备单表或单子表规格，用 jim-mcp 的 `inspect_import` 检查导入列与新增权限。工作簿留在业务后台，由操作者确认。按 jim-testing 对照本机基准和发布产物，按 jim-project 复核模块生命周期。

[设备巡检样例](skills/jim-crud/references/inspection.json) 演示非金额单据。改动前后使用 inspect_impact 和 audit_module，经授权执行 run_checks。升级前使用 jim upgrade-check 核对业务冲突和迁移，性能样本由 compare_business 复核。

## 多实例验收

单机保留 all。先用 pnpm jim runtime 或开发 MCP inspect_runtime 做离线检查。本机只读观测使用 pnpm jim runtime --live 或非离线模式下 inspect_runtime 的 live 参数。心跳缺失、无法观测、业务失败分别记录。参考后端 README 在专用环境复验任务接管、依赖中断、版本回退和浏览器菜单。
