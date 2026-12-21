# 小白田野日记 · 公众号排版 Skill

版本 **1.3.0**。规则见 [SKILL.md](SKILL.md)，更新历史见 [CHANGELOG.md](CHANGELOG.md)。本仓库只保留可复用规则、模板、通用图标及虚构测试示例，不含私人财务原稿、账单或原文章插图。

## 最简单的调用
把本仓库的 SKILL.md 和配套目录交给支持文件/仓库读取的 AI，或者在 ChatGPT 的 IP 项目中保留 Skill 文件和 ZIP。发送：

> 按小白田野日记排版。保留原文，按内容配图，生成完整预览和公众号正文，并检查手机端兼容性。

只提供 SKILL.md 可以指导排版；想精确复用模板和运行渲染器，需要完整仓库。ChatGPT 项目内文件不等于已安装的原生 Skill。

## 本地运行（Windows PowerShell 或 macOS/Linux）

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/demo.md --out-dir out
python -m unittest discover -s tests
```

将自己的文章 Markdown 放在仓库之外或 private/ 中；图片用相对路径 `![描述](image.jpg)` 插入。替换输入文件路径即可。用浏览器打开 out/preview.html，点击复制正文，然后在微信公众号后台粘贴；标题单独填写。若剪贴板或平台过滤图片，按 images/ 文件手动上传。预览页面的按钮不属于文章正文。

## GitHub 同步（建议私有仓库）

从提供的 `.bundle` 恢复已有提交：

```sh
git clone xiaobai-wechat-skill.bundle xiaobai-wechat-skill
cd xiaobai-wechat-skill
```

在 GitHub 创建一个名为 `xiaobai-wechat-skill` 的空白私有仓库（不要预建 README），复制实际 HTTPS 仓库地址。运行（替换占位地址）：

```sh
git remote add origin https://github.com/YOUR_USERNAME/xiaobai-wechat-skill.git
git push -u origin main --follow-tags
```

按 GitHub 提示在本机完成认证，不要把令牌贴给 AI。后续从 GitHub clone/pull，修改规则、脚本和测试，运行回归检查，然后 commit/push。也可通过 ZIP 解压后 git init，但不会保留初始提交历史。当前交付并未推送到远端。
