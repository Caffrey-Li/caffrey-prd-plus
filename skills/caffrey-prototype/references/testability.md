# 可测试约定

caffrey-prd-plus 生成的测试用例用“类型「文案」”描述元素，caffrey-test-runner 按 `caffrey-test-runner/references/web.md` 的规则找元素。原型按下表写，同一份用例就能直接在原型上执行，开发完成后再换成测试环境地址执行。

## 一、元素命名

| 用例写法 | 原型里怎么写 |
| --- | --- |
| 页面「X」 | 页面配置的 `title` 写 X，框架会放进导航栏的 h1 |
| 按钮「X」 | `<button type="button">X</button>`；只有图标时加 `aria-label="X"` |
| 链接「X」 | `<a>X</a>`；标签栏、左侧导航由框架按 `tabs` 生成 |
| 输入框「X」 | `<label for="id">X</label><input id="id">`，或 `aria-label="X"` |
| 下拉「X」 | 原生 `<select aria-label="X">`，第一项是未选择时显示的文字 |
| 单选、多选「X」 | `<label><input type="radio"> X</label>`、`<label><input type="checkbox"> X</label>` |
| 开关「X」 | `<label class="switch"><input type="checkbox" role="switch"> X</label>` |
| 日期、时段「X」 | 文字为 X 的按钮；选中的加 `aria-pressed="true"` |
| 文本「X」 | 页面上可见的文字 X |
| 卡片「X」 | `class="card"` 的元素包含文字 X；卡片列表用 `<ul class="list" aria-label="列表名">` |
| 弹窗「X」 | 弹窗配置的 `title` 写 X，框架会加上 `role="dialog"` |
| 区域、列表「X」 | 外层元素加 `aria-label="X"` |
| 提示 | 用 `P.toast()`，框架会加上 `role="status"` |

- 文案与 PRD 完全一致，包括标点；同名按钮出现在不同区域时，给区域加 `aria-label`，用例可以写 `按钮「确定」@弹窗「确认预约」`。
- 规则编号由 `P.n()` 生成，测试工具读不到；左侧页面目录也读不到，不会和页面上的文字冲突。
- 检查脚本会找出没有名称的按钮、没有标签的输入框。

## 二、数据场景和页面直达

- 左侧“演示数据”是 `区域「演示数据」`，每个场景是一个单选。用例需要特定数据时，在原型上执行的 setup 中加一步，例如 `click: 单选「今天无可约」@区域「演示数据」`。
- 每个页面都能用地址直接打开：`原型.html#/页面配置名`，例如 `#/list`。用例的 `env.PAGES` 可以写 `咨询师列表: file:///…/原型.html#/list`。
- 打开时也可以用 `?scenario=empty` 指定数据场景。

## 三、在原型上跑测试用例

1. 用 caffrey-prd-plus 根据同一份 PRD 生成测试用例和 YAML。
2. 把 YAML 的 `env.ENTRY` 改成原型文件的完整地址（如 `file:///Users/你的用户名/…/原型.html`），`env.ENV_TYPE` 写“原型”。
3. 需要特定数据的用例，在 setup 中加上选择对应数据场景的步骤；原型没有对应场景时，补场景或在执行前确认中说明。
4. 交给 caffrey-test-runner 执行，可以直接操作浏览器，也可以转成 Playwright 脚本。
5. 环境类型是“原型”时，测试技能给出**原型验证结论**而不是上线结论，并对每个失败判断原因：
   - 原型没按 PRD 做：改原型；
   - 用例写错，或写法和页面对不上：改用例；
   - PRD 本身缺失或矛盾：改 PRD，再同步原型和用例。
6. 开发完成后，同一份用例把 `ENTRY` 换成测试环境地址、`ENV_TYPE` 换成“测试”，把选择数据场景的步骤换成准备真实测试数据，再执行，得到上线结论。

仓库样例：`examples/prototype-interactive-lite-filter.html` 是按 `examples/example-lite-filter.md` 做的原型，`examples/demo/` 中的 7 条用例不做任何修改即可在它上面全部通过。
