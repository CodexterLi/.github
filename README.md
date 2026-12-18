# .github

这个账号下所有仓库默认使用的 issue 模板、PR 模板和贡献规范。

- 仓库自己没有这类文件时，GitHub 就用这里的；仓库自己有的，用它自己的。
- issue 模板和 PR 模板统一只放在这里。
- issue 模板更严格：仓库只要有自己的 `.github/ISSUE_TEMPLATE` 目录，这里的模板就一个都不用。想用这里的，先删掉仓库里的那个目录。
- 这个仓库必须公开（GitHub 的要求），只放公开信息。
- 标签清单在 [labels.json](labels.json)，模板自动打的标签和 `urgent` 都在里面。改了清单或新建仓库后，跑 `python3 scripts/sync-labels.py` 同步到你名下所有未归档的仓库：缺的新建，颜色和说明以清单为准，清单外的标签保持原样。只同步部分仓库时把 `owner/repo` 写在命令后面；加 `--dry-run` 先看会改什么。

规范本身见 [CONTRIBUTING.md](CONTRIBUTING.md)。
