# Jim NestJS Admin Skills

**Jim NestJS Admin v1.1.0** · Use the [matching versions](https://jim-nestjs-admin.github.io/doc/en/changelog/releases.html) of the server, admin UI and documentation.

Use the [device tutorial](https://jim-nestjs-admin.github.io/doc/en/quick/assistant.html) after your first login. To check a minimal export instead, start with the [neutral entry](skills/jim-crud/references/resource.json). Only add `--with-examples` to both export commands when you need the removable demo scripts.

Start with `jim-project` for deployment. Use `jim-testing` to separate input checks, container runs and restore drills. See [Docker and 1Panel](https://jim-nestjs-admin.github.io/doc/en/deployment/panel.html). The CLI and development MCP inspect files offline. On an authorized Linux host, check volume ownership with `node deploy/stack/panel.mjs --check` before starting. After startup use `--status` to verify the migration, mounts, image tags and health.

[简体中文](README.md) · [MIT License](LICENSE)

Project-specific guidance for AI assistants working on Jim NestJS Admin. Start with a read-only preview before writing files. The skill instructions are in Chinese.

## First device page

Follow [AI setup](https://jim-nestjs-admin.github.io/doc/en/ai-development/intro.html) to install `jim-project`, `jim-crud` and `jim-permission`. Confirm the active Skill paths, start the [offline MCP server](https://jim-nestjs-admin.github.io/doc/en/dev-mcp/connect.html), then use the [device walkthrough](https://jim-nestjs-admin.github.io/doc/en/quick/assistant.html) for preview, registration and testing. The alternative exercise below adds approvals.

## Develop a business plugin

See the [plugin guide](skills/jim-crud/references/plugin.en.md). In a built `server`, run `pnpm jim plugin create fulfillment ./my-plugin` for an order scaffold or export `plugin.json` in the generator. Call development MCP's `read_guide` with topic `plugin` and use `inspect_plugin` with public fields only. Omit scripts and file references. Authorized operators handle offline signing and [installation in the UI](https://jim-nestjs-admin.github.io/doc/en/modules/plugins.html).

## Preview an independent CRUD module

Run `pnpm jim module --help` on the matching backend. Call `inspect_module` with the [fulfillment order specification](skills/jim-crud/references/module.json). Look for `fulfillment-order` in `module.name`. Follow the [module guide](skills/jim-crud/references/module.en.md) to test reads, writes, permissions, deployment and restart with shared MySQL and Redis. For pure calculations, use the next section.

## Preview an independent calculation service

Run `pnpm jim service --help` on the matching backend. If the command is missing, check your version. Call development MCP's `inspect_module` with the [parcel specification](skills/jim-crud/references/service.json). Expect `service.name` to equal `warehouse-parcel`. Follow the [service guide](skills/jim-crud/references/service.en.md) to check permissions and the worker before an operator updates settings and restarts the host. By default, computation stays in the application.

## Compare token usage

Read the [batch format and controls](https://jim-nestjs-admin.github.io/doc/en/ai-development/usage.html#experiment). Run `node --test tests/usage.test.mjs` for synthetic checks and `node tools/usage.mjs sample.json` for one anonymized four-group batch. Use Node 22 without additional packages. No model calls are made. Keep raw exports and configuration secrets outside Git.

## Install in a project

For the optional supplier exercise, use the two Skills below. Skip this installation for the device tutorial.

With Node.js and Git installed, open the directory containing server and admin. Use the [Skills CLI](https://github.com/vercel-labs/skills) to list skills from the public repository and copy two into the current Codex project.

```sh
npx skills@1.11.0 add Jim-NestJS-Admin/skills --list
npx skills@1.11.0 add Jim-NestJS-Admin/skills --skill jim-crud jim-approval --agent codex --copy
```

Build the backend in a development copy. From `server`, run `pnpm jim plan ../.agents/skills/jim-crud/references/inspection.json --approval` for a workspace install. For the server bundle use `.agents/` in place of `../.agents/`. Select the example next to the active skill.

If you already have a checkout, replace `Jim-NestJS-Admin/skills` with its local path. Check for bundled copies in server before installing a skill with the same name. Keep one source per skill. Reinstall to update copied files. Installation does not start MCP, provision databases or grant write access.

## Try supplier onboarding

Ask your assistant to handle these requests separately.

> Use $jim-crud to check for an existing supplier module. Mask contact numbers for regular users. Preview the changes without writing files.

> Use $jim-approval to review supplier submissions. Include only the name in the snapshot. Explain how to prevent stale submissions and list the tests.

Expect the assistant to identify the existing `purchasing/supplier` module, preserve custom code and distinguish document access, submission and workflow permissions. Check the branch if the example is absent. Compare the plan with `pnpm jim plan supplier --approval` in a built server checkout.

## Select a skill

| Skill | Task |
| --- | --- |
| [jim-project](skills/jim-project/SKILL.md) | Plan a new project and resolve module dependencies |
| [jim-crud](skills/jim-crud/SKILL.md) | Plan and preview a CRUD module |
| [jim-backend](skills/jim-backend/SKILL.md) | Extend an existing NestJS service or API |
| [jim-frontend](skills/jim-frontend/SKILL.md) | Adapt Vue forms, lists and details |
| [jim-permission](skills/jim-permission/SKILL.md) | Trace menu, data and field permissions |
| [jim-approval](skills/jim-approval/SKILL.md) | Connect an existing document to approval and write-back |
| [jim-workflow](skills/jim-workflow/SKILL.md) | Change approval rules, hooks and task transitions |
| [jim-cms](skills/jim-cms/SKILL.md) | Model multilingual content and site navigation |
| [jim-member](skills/jim-member/SKILL.md) | Handle member sign-in and device sessions |
| [jim-mcp](skills/jim-mcp/SKILL.md) | Choose and test development or business MCP |
| [jim-testing](skills/jim-testing/SKILL.md) | Select and run isolated regression checks |
| [jim-security](skills/jim-security/SKILL.md) | Review and harden data handling and dependencies |
| [jim-code-review](skills/jim-code-review/SKILL.md) | Review a proposed change across repositories |

## Compatibility and maintenance

Reference revisions are [server 35ce4b7](https://github.com/Jim-NestJS-Admin/server/commit/35ce4b7e172c90ba4fcaff571c2d7be3efb51183) · [admin 7ae61cc](https://github.com/Jim-NestJS-Admin/admin/commit/7ae61cc5f5c74d521edc49f69976458c7f965c58). Some features may still be on review branches. Each skill is independently installable. Local discovery and project-level copying for Codex were tested. Other clients still need verification.

With Python 3 and PyYAML, run `python tests/check.py`. If server and admin are sibling checkouts, run `python tests/check.py --workspace ..` to check referenced source paths. Neither check accesses a database or evaluates model behavior.

The basic check covers local links, JSON examples and E2E safeguards. After building the trusted server checkout, run `python tests/check.py --workspace .. --cli` from this repository to check CLI help, bilingual guide parity and previews in both install locations. Update the pinned CI revisions when updating bundled guides.

## Verify a request with line items

Start with the [supply request](skills/jim-approval/references/supply.json). Ask $jim-crud for a preview, $jim-approval to check self-approval protection and amount write-back, and $jim-mcp to report missing evidence with project_doctor. Reserve the CLI --live flag for a local development environment.

Use jim-crud for plan_upgrade and file verification, jim-mcp for scoped analytics and conditional submission reviews, and jim-testing to close temporary services after isolated checks.

### Module lifecycle and transactions

Use jim-project to check the keep list and archival impact. In jim-mcp, preview with the development tools `discover_modules`, `preview_profile`, `preview_install` and `plan_composition`. Follow jim-testing to verify permissions, idempotent replay, rollback and recovery in an approved isolated database. Only trusted server jobs execute business writes.

### Shipping multiple modules

Build server and preview the registry, dictionary and permission changes for `*.jim.json` with the development MCP tool `preview_module_sync` or `pnpm jim sync`. After approval, apply the digest with the CLI and run `pnpm jim sync --check`. Inspect the parallel batches with `plan_composition`, then verify pause and recovery in **Task Center → Orchestration**. Report offline checks separately from observed business results.

New previews include a .jim.json declaration. Simulate a target with preview_module_sync, then review direct changes and dependents. Review the declaration, registry and rollout separately. Pass policy to plan_composition to check mandatory steps. Verify recovery in the orchestration history.

### Diagnose before installation

Call the development MCP tool `diagnose_delivery` or run `pnpm jim delivery` in server. Review environment, contract and registry findings with the developer. Get separate approvals for registry writes and local migrations. Test both owner recovery and denial for a second account.

## From connection to acceptance

Call `inspect_readiness` on the development MCP server first, or build server and run `pnpm jim readiness`. Resolve blockers before inspect_module, preview_spec and human diff review. See jim-project for setup and rollback, jim-security for TOTP and SSO, and jim-testing for build and loopback checks.

Start with the `assembly` report from `inspect_readiness` or run `pnpm jim readiness --check` in server. Use jim-project for registry drift, jim-security for authenticator recovery and logout events, and jim-testing for runtime evidence.

## Bulk creation and regression checks

Use jim-crud for single-table or one-child specs and jim-mcp with `inspect_import` to review columns and create permissions. Keep workbooks in the admin UI for human confirmation. Follow jim-testing for local baseline comparisons and release checks, and jim-project for lifecycle verification.

The [inspection example](skills/jim-crud/references/inspection.json) covers non-priced lines. Use inspect_impact and audit_module before requesting run_checks. Check local conflicts and migrations with jim upgrade-check and compare sanitized measurements with compare_business.

## Multi-instance checks

Keep all for single-process deployments. Run pnpm jim runtime or the development MCP tool inspect_runtime offline first. For loopback observations use pnpm jim runtime --live or pass live to inspect_runtime outside offline mode. Distinguish a missing heartbeat from an unavailable observation and a failed operation. Follow the server README to test takeover, dependency outages, rollback and menu navigation in isolation.
