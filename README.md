# DraftGap User Guide

**English** · [简体中文](README.zh-CN.md) · **[Try it online](https://draftgap.hyiki.sbs/)**

Use DraftGap to plan a League of Legends draft, compare matchups, or import a match and see how swapping one champion changes each team's estimated win rate.

## Try a sample draft

Open the [online version](https://draftgap.hyiki.sbs/) and choose **Quick JSON → Load sample → Load into board**. A full 5v5 draft opens in **Draft Analysis**.

You can also paste your own draft into **Quick JSON** using the [sample format](examples/draft.json). Choose **Predict** to preview the result or **Load into board** to replace the current draft.

On mobile, open the **⋮** menu in the upper right to find **Quick JSON** and **LoL market lineups**. Use the language icon to switch champion names between English and Simplified Chinese.

## Pick and ban champions

1. Open **Draft** and select an empty slot on the **Ally** or **Opponent** side.
2. Search by champion name or filter by role. **Winrate** shows the selected team's estimated win rate if you pick that champion. Click a champion to add them.
3. To compare two picks, select a champion already on the board and choose a replacement from the list. Both teams' estimates update automatically.
4. To ban a champion, select an empty slot under **Bans** and choose a suggestion. Click a filled slot and select **Remove ban** to undo it.

To start over with one team, open **⋮ → Reset team** next to its name. This clears its picks and bans.

![Draft board with both teams, suggested champions and estimated win rates](docs/images/01-draft-board.png)

## Import a match from Market

1. Open **Market**, select a match under **Matches**, then choose a specific game under **Games**.
2. Review the picks and bans. Under **Load which team as allies?**, select the team you want on the Ally side.
3. Click **Load Game N into DraftGap**. The board fills each team's slots with the picks and bans DraftGap recognizes, then opens the analysis.

If the lineup is still pending, try **Refresh lineup** later. Some matches only publish picks. Missing ban slots stay empty, so you can fill them in under **Draft**.

![Market showing the match list, game selection and choice of allied team](docs/images/02-market-lineup.png)

## Read the analysis

Open **Draft Analysis** and start with **Winrate**. Click a card to jump to its breakdown.

| Section | What to look for |
| --- | --- |
| **Winrate** | Each team's estimated win rate with the current picks |
| **Champions** | Each champion's base win rate in the selected role |
| **Matchups** | Which champions have an advantage against each other. Choose **Head 2 Head** for same-role matchups or **All** for every pairing across teams |
| **Duos** | Which pairs of teammates work well together |
| **Scaling** | How the relative advantage shifts as the game goes on |

[View a sample analysis](docs/images/03-analysis.png)

Estimates reflect draft statistics only. Individual games can turn out differently. DraftGap uses current data even for past matches, so your results may differ from the screenshots.

## Check for data updates

On desktop, **Patch** shows which game patch the statistics cover. Hover over **Last updated** to see when the statistics for that patch were published.

By default, the service checks both current-patch and 30-day statistics at startup and every five minutes. It loads new data automatically. To check immediately, choose **⋮ → Refresh datasets**. The timestamp stays the same until new data is available.

## Run locally (optional)

On the project's GitHub page, choose **Code → Download ZIP**. Extract the archive and open a terminal in the project folder. Choose one of the two methods below. Both use local port 8765 by default.

The first run needs an internet connection to download the data. Once the service starts, open <http://127.0.0.1:8765/>. Press `Ctrl+C` in the terminal to stop it.

### Start with Python

Install Python 3.10 or later and run the following command.

```bash
python3 draftgap_model.py --serve
```

If Windows can't find `python3`, try `py draftgap_model.py --serve`.

For **League Client sync**, run DraftGap with Python on the same computer as the League of Legends client. During Champion Select, click **Sync with league client** on the local page to read both teams' picks and bans. The online version and the Docker setup below cannot access your local client.

### Start with Docker

Install and start Docker. In the project folder containing the `Dockerfile`, build the image and start the container.

```bash
docker build -t draftgap-rea .
docker run --rm -p 127.0.0.1:8765:8765 -v draftgap-data:/app/data draftgap-rea
```

When you stop the service, Docker removes the container and keeps the downloaded data in the `draftgap-data` volume. Run just the second command to start it again. After updating the project code, rebuild the image first.

## Disclaimer

This project is provided **for entertainment and educational use by League of Legends enthusiasts only**. It is not a betting, gambling, or professional coaching tool, and its predictions are not guarantees. Use it at your own risk.

League of Legends and all related names, assets, and data belong to their respective owners. Respect [DraftGap](https://draftgap.com/)'s terms of service, dataset usage boundaries, and Riot's developer policies. Do not commercially redistribute the datasets or this service.

This project is neither affiliated with nor endorsed by DraftGap.

---

© 2026 HyiKi · [GPL-3.0](LICENSE)
