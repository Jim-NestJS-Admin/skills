---
name: jim-frontend
description: 修改 Jim NestJS Admin 已有 Vue 3 页面、侧栏、个人中心、上传队列、PlusForm 表单、虚拟表格、工具栏、详情、左右分栏或国际化时使用。
---

# Jim 前端页面

修改 CRUD 时先读 `admin/src/components/Crud/README.md` 和 `admin/src/components/Crud/types.ts`，找到同资源的页面、端口及生成接口。先判断问题来自 Schema、通用组件还是页面插槽，避免单页例外改变所有列表。

## 导航与文件中心

工作台垂直导航由 `admin/src/layout/components/lay-sidebar/NavVertical.vue` 组织。折叠按钮放在面包屑左侧，账号入口固定在侧栏底部。一级图标在 `admin/src/layout/components/lay-sidebar/components/sideIcons.ts` 映射，保留自定义图标回退和服务端菜单值。个人中心用 `admin/src/views/system/AccountSettings.vue` 的 RouterLink 和局部样式，避免继承工作台菜单背景。

文件中心复用 `admin/src/views/file/FileUpload.vue` 和 `admin/src/views/file/upload-queue.ts`。拖放仅限文件管理主区域。右下角进度面板可收起，避开分页，无遮罩、无焦点锁。追加文件串行处理，预览切页保留队列，会话重置时中止并清空。

## 修改入口

- 列表与详情优先复用 CrudPage、CrudRecordDetails 和字典显示组件。新增与编辑沿用 PlusForm。预校验通过 CrudPort.validate 返回字段消息，编辑器失败保留草稿和子表，列表错误留在列表区。
- 资源或 pageKey 改变时用 Vue 的 key 重新挂载，检查旧请求晚返回不会覆盖新数据。左右分栏给表格父容器确定高度及 `min-height: 0`。检查 `admin/src/components/Crud/CrudVirtualTable.vue` 的独立渲染路径，普通表插槽未必影响虚拟表。
- 复用项目工具栏。搜索放在筛选项末尾，高级查询靠刷新，批量动作在新增区展示选中数。按既有权限处理操作，隐藏或脱敏字段不从原始对象补值。
- 同步 `admin/locales/zh-CN.yaml`、`admin/locales/en.yaml` 或页面现有双语资源。表单标签置顶，检查英文长文本。

## 验收

运行相关的 `admin/test/crud-layout.browser.mjs` 或 `admin/test/crud-rank.browser.mjs`。覆盖 390px、桌面、切换左树、滚动后打开行菜单、取消操作及权限变化。确认弹层仍指向正确的记录 ID。

## 审批单据布局

复用 `admin/src/components/Crud/BusinessDocument.vue`。单号和合计放页首，基础信息随容器分列。明细支持数值右对齐与明确指定可合计列，窄屏切换为逐行展示。引用和附件用具名插槽。禁止从掩码字段推导金额。预览、历史与详情保持同一字段语义，办理区域保留在工作流宿主。

默认业务菜单和标题复用 `documents.<module>.<business>.title`，双语键齐全且中文匹配时才替换，保留自定义菜单。创建时间等系统列回退到 `businessDoc.fields`。审批单使用 `_display` 呈现可见名称，历次送审复用 `SubmissionHistory`，历史只读，核验中英文与 390px。

## 共享布局与生命周期

双栏复用 `admin/src/components/Crud/useSplitLayout.ts`。用容器宽度核对字典与页面配置的上下排列。跨业务请求使用 `admin/src/platform/useRequestScope.ts`，避免反向依赖 workflow。生成器切换会话或卸载时取消校验，旧响应不能覆盖新表单。检查首次登录、退出重登和菜单标签恢复。

## 逐页验收

在 admin 下运行 `node test/page-matrix.browser.mjs`。对新增内置导航页补齐合成数据、可见状态和只读角色断言。用 `node test/crud-layout.browser.mjs` 复核普通表、虚拟表、窄栏与撤权。复用 useCrudActions 和 useSpecSources。页面夹具不代表后端实际授权通过。
