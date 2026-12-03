你好，我要继续维护一个开源项目 caffrey-prd-plus（给产品经理用的 PRD 技能包，含写 PRD、交互原型和执行测试三个技能）。之前由其他账号或 Agent 开发，现在由你继续。

请先做这几件事，做完告诉我结果，不要改任何内容：

1. 读取仓库 https://github.com/Caffrey-Li/caffrey-prd-plus 中的 `AGENTS.md`、`docs/HANDOFF.md`（交接文档）、`CHANGELOG.md`、`skills/caffrey-prd-plus/SKILL.md` 和 `skills/caffrey-prd-plus/references/prd-template.md`。
2. 用三五句话告诉我：项目现在是什么版本、核心设计是什么、正在进行的任务做到哪一步。
3. 检查你能不能推送到这个仓库；不能的话，告诉我怎么授权。
4. 按交接文档第五节第 6 步打插件包（含三个技能），用 `claude plugin validate` 校验通过后发给我，我上传到这个账号的 Claude 插件里；我已经装过插件时跳过这一步。
5. 根据交接文档第七节的进度，告诉我下一步建议做什么，等我确认后再开始。

之后按 `AGENTS.md` 的规则工作：
- 交接文档“核心设计”里的决定，改动前先问我。
- 每次执行完：按需发版、删除不需要的文件、更新 `docs/HANDOFF.md`、提交推送。
- 回复用中文，简洁。
