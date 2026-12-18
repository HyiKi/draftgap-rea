# DraftGap 阵容分析使用手册

[English](README.md) · **简体中文** · **[在线试用](https://draftgap.hyiki.sbs/)**

在《英雄联盟》选人时，用 DraftGap 比较候选英雄和对位。复盘时，导入比赛阵容，换一个英雄，看看双方的预估胜率如何变化。

## 先试一局

打开[在线版](https://draftgap.hyiki.sbs/)，依次点击 **Quick JSON → Load sample → Load into board**。页面会载入一套完整的 5v5 阵容，自动打开 **Draft Analysis**。

你也可以在 **Quick JSON** 中按[示例格式](examples/draft.json)粘贴自己的阵容。点 **Predict** 只查看预测，点 **Load into board** 会替换当前棋盘。

手机上可从右上角的 **⋮** 菜单打开 **Quick JSON** 或 **LoL market lineups**。想显示中文英雄名，点击语言图标，选择 **Simplified Chinese**。

## 手动选人和禁用

1. 打开 **Draft**，点击己方（**Ally**）或对手（**Opponent**）的空位。
2. 输入英雄名搜索，或按位置筛选。候选表里的 **Winrate** 表示选下该英雄后，这一方的预估胜率。点击英雄即可选入。
3. 想比较两个英雄，先选中棋盘上已有的英雄，再从候选表选另一个。双方胜率会随之更新。
4. 想禁用英雄，点击该队 **Bans** 栏的空位，再点禁用建议。点击已禁用的英雄，选择 **Remove ban** 即可撤销。

要重新开始，打开队伍旁的 **⋮ → Reset team**，清空该队的选人和禁用。

![Draft 棋盘，左右为双方阵容，中间为候选英雄及预估胜率](docs/images/01-draft-board.png)

## 从 Market 导入比赛

1. 点击 **Market**，在 **Matches** 中选择比赛，再从 **Games** 中选择具体一局。
2. 核对选人和禁用，在 **Load which team as allies?** 下选择你想作为己方的队伍。
3. 点击 **Load Game N into DraftGap**。双方已识别的英雄和禁用会按队伍填入棋盘，页面自动打开分析。

如果阵容尚未公布，稍后点 **Refresh lineup** 重试。部分比赛只公布选人，缺少的禁用位会留空。导入后可回到 **Draft** 手动补齐。

![Market 中选择比赛、局次和己方队伍](docs/images/02-market-lineup.png)

## 读懂阵容分析

打开 **Draft Analysis**，先看 **Winrate**，再点击其他卡片查看明细。

| 页面项目 | 可以看什么 |
| --- | --- |
| **Winrate** | 双方当前阵容的综合预估胜率 |
| **Champions** | 每个英雄在所选位置的基础胜率 |
| **Matchups** | 双方英雄之间的克制关系。选 **Head 2 Head** 看同位置对位，选 **All** 看全部组合 |
| **Duos** | 同队哪些英雄搭配起来表现更好 |
| **Scaling** | 随着对局时间推移，哪一方的相对优势更大 |

[查看分析页示例](docs/images/03-analysis.png)

胜率只反映阵容的统计表现，无法保证比赛结果。导入历史比赛时，系统也会用当前数据重新计算，结果可能与截图不同。

## 查看数据更新

电脑端页面顶部的 **Patch** 显示当前数据对应的游戏版本。将鼠标移到 **Last updated** 上，可以查看这份版本数据的发布时间。

服务启动时会检查当前版本和近 30 天的统计数据，之后默认每 5 分钟检查一次，有更新就自动载入。选择 **⋮ → Refresh datasets** 可立即检查。如果没有新数据，发布时间会保持不变。

## 在本机运行（可选）

在项目主页点击 **Code → Download ZIP**，解压后在项目目录打开终端。下面两种方式任选一种，默认都使用本机的 8765 端口。

首次启动需要联网下载数据。启动完成后，打开 <http://127.0.0.1:8765/>。使用完毕后，在终端按 `Ctrl+C` 停止服务。

### 使用 Python 启动

安装 Python 3.10 或更高版本后，运行以下命令。

```bash
python3 draftgap_model.py --serve
```

如果 Windows 提示找不到 `python3`，可改用 `py draftgap_model.py --serve`。

如需**同步游戏客户端**，请在运行《英雄联盟》客户端的同一台电脑上使用 Python 启动。进入选人阶段后，在本地页面点击 **Sync with league client**，即可读取双方选人和禁用。在线版和下方的 Docker 启动方式均无法读取本机客户端。

### 使用 Docker 启动

安装并启动 Docker 后，在包含 `Dockerfile` 的项目目录中构建镜像并启动容器。

```bash
docker build -t draftgap-rea .
docker run --rm -p 127.0.0.1:8765:8765 -v draftgap-data:/app/data draftgap-rea
```

停止服务后，Docker 会自动删除容器，已下载的数据会保留在 `draftgap-data` 卷中。下次启动只需再运行第二条命令。更新项目代码后，请先重新构建镜像。

## 免责声明

本项目**仅提供给英雄联盟爱好者用于娱乐和学习**。它不是博彩、赌博或专业教练工具，预测结果不构成任何保证，使用风险由使用者自行承担。

英雄联盟及相关名称、素材和数据归各自权利人所有。请遵守 [DraftGap](https://draftgap.com/) 的服务条款、数据集使用边界和 Riot 开发者政策。请勿将数据集或本服务用于商业再分发。

本项目与 DraftGap 无隶属或背书关系。

---

© 2026 HyiKi · [GPL-3.0](LICENSE)
