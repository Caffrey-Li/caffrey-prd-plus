#!/usr/bin/env python3
"""检查 caffrey-prototype 生成的交互原型。

用法：python3 scripts/check_prototype.py <原型.html>

1. 静态检查：单文件、不引用外部资源、包含框架和 Prototype 配置。
2. 运行检查（装了 Python 版 Playwright 时）：按每个数据场景打开每个页面，检查
   - 脚本没有报错；
   - 页面标题（h1）与配置一致；
   - data-go、data-tab、data-open、data-action 指向的页面、弹窗、操作都已定义；
   - 按钮、链接有可读名称；输入框、下拉、开关有标签——测试用例才能用“类型「文案」”找到它们。
   设 PW_CHANNEL=chrome 时用本机 Chrome。没有 Playwright 时只做静态检查，并提示安装方法。

有错误时退出码为 1。
"""
import os
import re
import sys
from pathlib import Path

RUNTIME_JS = r"""
async () => {
  const P = window.__PROTO__;
  if (!P) return { fatal: '页面没有调用 Prototype({...})，或框架脚本出错' };
  const cfg = P.cfg, problems = [], seen = [];
  const keys = Object.keys(cfg.scenarios || { default: 1 });
  const radios = [...document.querySelectorAll('input[name="proto-scenario"]')];
  const nameOf = (el) => (el.getAttribute('aria-label') || (el.labels && el.labels[0] && el.labels[0].textContent) ||
    el.getAttribute('placeholder') || el.textContent || el.getAttribute('title') || '').replace(/\s+/g, '');
  for (const key of keys) {
    const r = radios.find((x) => x.value === key);
    if (r) { r.checked = true; r.dispatchEvent(new Event('change', { bubbles: true })); }
    for (const name of Object.keys(cfg.screens)) {
      const where = `场景「${(cfg.scenarios || {})[key] || key}」页面「${cfg.screens[name].title}」`;
      try { P.tab(name); } catch (e) { problems.push(`${where}：打开时报错 ${e.message}`); continue; }
      const dev = document.getElementById('device');
      const h1 = dev.querySelector('h1');
      if (!h1 || h1.textContent.trim() !== cfg.screens[name].title) problems.push(`${where}：页面标题 h1 应为「${cfg.screens[name].title}」`);
      dev.querySelectorAll('[data-go],[data-tab]').forEach((el) => {
        const t = el.dataset.go || el.dataset.tab;
        if (!cfg.screens[t]) problems.push(`${where}：跳转到未定义的页面 ${t}`);
      });
      dev.querySelectorAll('[data-open]').forEach((el) => {
        if (!cfg.modals || !cfg.modals[el.dataset.open]) problems.push(`${where}：打开未定义的弹窗 ${el.dataset.open}`);
      });
      dev.querySelectorAll('[data-action]').forEach((el) => {
        if (!cfg.actions || !cfg.actions[el.dataset.action]) problems.push(`${where}：未定义的操作 ${el.dataset.action}`);
      });
      dev.querySelectorAll('button,a').forEach((el) => { if (!nameOf(el)) problems.push(`${where}：有按钮或链接没有文字或 aria-label`); });
      dev.querySelectorAll('input:not([type=hidden]),select,textarea').forEach((el) => {
        const named = el.getAttribute('aria-label') || (el.labels && el.labels.length) || el.getAttribute('placeholder');
        if (!named) problems.push(`${where}：有输入框、下拉或开关没有标签（label 或 aria-label）`);
      });
      seen.push(where);
    }
  }
  const first = radios.find((x) => x.value === keys[0]);
  if (first) { first.checked = true; first.dispatchEvent(new Event('change', { bubbles: true })); }
  P.tab(cfg.start);
  return { problems: [...new Set(problems)], screens: Object.keys(cfg.screens).length,
           modals: Object.keys(cfg.modals || {}).length, scenarios: keys.length, checked: seen.length };
}
"""


def static_check(text: str) -> list:
    errors = []
    if re.search(r"""<(script|link|img|iframe)[^>]+(src|href)\s*=\s*["']?(https?:)?//""", text, re.I):
        errors.append("引用了外部资源（脚本、样式、图片）。原型必须是离线可打开的单文件")
    if re.search(r"""url\(\s*["']?(https?:)?//""", text, re.I) or re.search(r"@import", text, re.I):
        errors.append("样式里引用了外部字体或图片")
    if "框架开始：运行脚本" not in text or "window.Prototype" not in text:
        errors.append("缺少原型框架：请从技能的 assets/template.html 复制，框架部分不要修改")
    if not re.search(r"Prototype\(\s*\{", text.split("框架结束 =====")[-1]):
        errors.append("缺少 Prototype({...}) 原型配置")
    if "【需求名称】" in text:
        errors.append("还有模板占位文字「【需求名称】」没有替换")
    return errors


def runtime_check(path: Path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, ["未安装 Python 版 Playwright，跳过运行检查。安装：pip install playwright && python -m playwright install chromium"]
    errors = []
    with sync_playwright() as p:
        kw = {"channel": os.environ["PW_CHANNEL"]} if os.environ.get("PW_CHANNEL") else {}
        try:
            browser = p.chromium.launch(**kw)
        except Exception as e:  # 浏览器没装
            return None, [f"浏览器无法启动，跳过运行检查：{str(e).splitlines()[0]}。运行 python -m playwright install chromium，或设 PW_CHANNEL=chrome"]
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("pageerror", lambda e: errors.append(f"脚本报错：{e}"))
        page.on("console", lambda m: m.type == "error" and errors.append(f"控制台错误：{m.text}"))
        page.goto(path.resolve().as_uri())
        page.wait_for_timeout(300)
        result = page.evaluate(RUNTIME_JS)
        browser.close()
    if result.get("fatal"):
        return None, errors + [result["fatal"]]
    return result, errors + result["problems"]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("用法：python3 scripts/check_prototype.py <原型.html>")
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    errors = static_check(text)
    info, problems = runtime_check(path)
    notes = [p for p in problems if p.startswith(("未安装", "浏览器无法启动"))]
    errors += [p for p in problems if p not in notes]
    errors = list(dict.fromkeys(errors))
    print(f"原型：{path.name}（{len(text.encode('utf-8')) // 1024} KB）")
    if info:
        print(f"运行检查：{info['screens']} 个页面、{info['modals']} 个弹窗、{info['scenarios']} 个数据场景，共检查 {info['checked']} 次")
    for n in notes:
        print("提示：" + n)
    if errors:
        print(f"发现 {len(errors)} 个问题：")
        for e in errors:
            print("- " + e)
        sys.exit(1)
    print("检查通过")


if __name__ == "__main__":
    main()
