---
name: jim-member
description: 开发或排查 Jim NestJS Admin 独立会员登录、站点入口和单设备会话撤销。后台管理员登录不适用。
---

# Jim 会员与设备

**E2E 前置检查**　按 jim-testing 核对 DB_HOST、DB_TEST_NAME 与实际连接，须为本轮独占且明确获准清空的 `_test` 库，和业务库分离。Redis 使用独立实例或本轮独占前缀，核实清理范围，禁用外发。生产、预发布、环境不明或缺少清理授权时停在静态审查，不运行测试。

先核对 `server/src/modules/member/service/access.ts`、`server/src/modules/member/service/login.ts` 和 `admin/src/views/member/client.vue`。区分会员身份、后台操作者、入口配置和单次登录会话，勿复用后台管理员令牌读取会员接口。

## 登录与设备

- 按租户、clientId、渠道检查启用状态。Web 入口还要核对站点、绑定域名和请求 Origin，区分域名和完整来源。初始化时会员依赖 CMS。APP 不得冒用 Web 入口。
- 沿用访问服务校验签名、受众、过期、租户与会话，并比对账号。撤销后即使令牌没过期，也应拒绝读取。验证失败不得输出令牌、验证码、手机号原文或平台密钥。
- 在 `admin/src/views/member/account.vue` 对照 `server/src/modules/member/service/admin.ts`，确认动作针对单设备、全部会话还是禁用账号。真实账号下线、发送短信或调用真实微信前先核对授权与目标。

## 隔离回归

参考 `server/test/member.e2e-spec.ts`。对同一测试会员建立网站和 APP 两个会话，撤销 APP 后用原凭据分别验证 APP 失效、网站仍可访问。再验证其他租户不可撤销该会话，错误站点来源被拒。仅看到在线列表减少不足以证明访问失效。

## 受限帮助页

演示脚本需用源仓或在创建时加 `--with-examples`。对照 `server/examples/nuxt-member/private-help.ts`。专用站点的域名、入口、租户与分发凭据在服务器固定绑定。每次读取正文和附件前请求会员本人接口，匿名、他站、停用、退出都要用旧链接验拒。禁止把密钥下发浏览器或接入公共代理。
