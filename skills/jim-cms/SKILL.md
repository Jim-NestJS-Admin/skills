---
name: jim-cms
description: 为 Jim NestJS Admin 的多站点 CMS 配置动态内容、导航、翻译、发布和 Nuxt 内容读取。
---

# Jim 多语言内容

**E2E 前置检查**　按 jim-testing 核对 DB_HOST、DB_TEST_NAME 与实际连接，须为本轮独占且明确获准清空的 `_test` 库，和业务库分离。Redis 使用独立实例或本轮独占前缀，核实清理范围，禁用外发。生产、预发布、环境不明或缺少清理授权时停在静态审查，不运行测试。

先确认站点、语言、栏目和读取方。内容模型负责数据，Nuxt 负责展示。只需录入动态内容时复用现有模型、表单和 CRUD，无需为每个页面增加实体或布局设计器。

## 两个站点的 FAQ 示例

1. 从 `admin/src/views/cms/workspace.ts` 和 `admin/src/views/cms/ContentEditor.vue` 核对站点切换、模型和语言选择。分别确认两个站点所属业务租户、域名、默认语言及支持语言。业务租户不可用时先诊断登录身份和套餐，别放开 platform 写权限。
2. 统一 FAQ 字段约定，如 question、answer 和排序。先确认模型归属，每个站点分别维护内容记录及翻译。单份站点设置与多条问答分开管理。图片沿用 ContentMedia，引用通过 ContentReference 校验。
3. 检查 `admin/src/views/cms/SiteMenu.vue`、`server/src/modules/cms/service/menu.ts`，为每个站点设置独立菜单、目标与各语言标题。后台管理菜单不参与网站导航。
4. 对照 `server/src/modules/cms/service/distribution.service.ts` 的站点鉴权、语言回退及发布过滤。区分菜单与内容缺译行为。避免把服务端密钥下发到浏览器。需要审核时复用已有送审，发布需明确授权。

参考 `server/test/cms.e2e-spec.ts`，用同名栏目和不同答案验证站点隔离、缺译回退开关、草稿不可见、撤回或下架后的读取。

## 双站撤回

在两站发布同路径中英文内容，再改草稿，核对分发仍为发布版。先撤译文验证回退，再撤全部语言并复查旧附件和另一站。受限内容另建专用站，分发凭据只授予会员服务端，并按 jim-member 逐次核验访问。
