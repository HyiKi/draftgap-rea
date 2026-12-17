"""Behaviour tests for the DraftGap model reimplementation.

Run from the project root:

    python3 -m unittest discover -s tests -v

The full captured-page comparison lives in ../validate_fidelity.py.
"""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import draftgap_model as dgm  # noqa: E402

DATA_DIR = os.environ.get("DRAFTGAP_DATA_DIR", str(ROOT / "data"))

# Numeric page values are captured from the live DraftGap page for this
# dataset.  Upstream refreshes the data daily, so exact-value assertions are
# only meaningful for the captured snapshot.
CAPTURED_DATASET_DATE = "2026-11-15T18:27:27.113Z"

FULL_DRAFT = {
    "allies": [
        {"champion": "Maokai", "role": "top"},
        {"champion": "Viego", "role": "jungle"},
        {"champion": "Karthus", "role": "middle"},
        {"champion": "Kalista", "role": "bottom"},
        {"champion": "Thresh", "role": "support"},
    ],
    "opponents": [
        {"champion": "Camille", "role": "top"},
        {"champion": "Lee Sin", "role": "jungle"},
        {"champion": "Seraphine", "role": "middle"},
        {"champion": "Kai'Sa", "role": "bottom"},
        {"champion": "Soraka", "role": "support"},
    ],
}


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model = dgm.load_model(DATA_DIR)
        cls.baseline = cls.model.analyze(FULL_DRAFT)

    def test_page_values(self) -> None:
        result = self.baseline
        if self.model.current.date != CAPTURED_DATASET_DATE:
            # The captured numbers no longer apply after an upstream refresh;
            # keep the cross-checks that must hold for any dataset.
            self.assertAlmostEqual(
                result["prediction"]["allyWinrate"]
                + result["prediction"]["opponentWinrate"],
                1.0,
                places=12,
            )
            self.assertEqual(
                [row["role"] for row in result["breakdown"]["allies"]["rows"]],
                [0, 1, 2, 3, 4],
            )
            return
        self.assertEqual(result["prediction"]["ally"]["championWinrateText"], "49.29")
        self.assertEqual(result["prediction"]["ally"]["matchupWinrateText"], "52.27")
        self.assertEqual(result["prediction"]["ally"]["duoWinrateText"], "53.17")
        self.assertEqual(result["prediction"]["allyWinrateText"], "58.58")
        self.assertEqual(result["prediction"]["opponent"]["championWinrateText"], "45.28")
        self.assertEqual(result["prediction"]["opponent"]["matchupWinrateText"], "47.73")
        self.assertEqual(result["prediction"]["opponent"]["duoWinrateText"], "50.81")
        self.assertEqual(result["prediction"]["opponentWinrateText"], "41.42")
        self.assertEqual(
            [row["totalText"] for row in result["breakdown"]["allies"]["rows"]],
            ["49.78", "48.81", "51.39", "53.03", "51.73"],
        )
        self.assertEqual(result["breakdown"]["allies"]["totals"]["totalText"], "54.73")

    def test_role_inference_matches_explicit_roles(self) -> None:
        payload = {
            "allies": [{"champion": entry["champion"]} for entry in FULL_DRAFT["allies"]],
            "opponents": [
                {"champion": entry["champion"]} for entry in FULL_DRAFT["opponents"]
            ],
        }
        result = self.model.analyze(payload)
        self.assertEqual(
            result["prediction"]["allyWinrateText"],
            self.baseline["prediction"]["allyWinrateText"],
        )
        self.assertEqual(
            [entry["roleName"] for entry in result["draft"]["allies"]],
            ["Top", "Jungle", "Middle", "Bottom", "Support"],
        )
        self.assertTrue(all(entry["roleInferred"] for entry in result["draft"]["allies"]))
        for entry in result["draft"]["allies"]:
            probabilities = entry["roleProbabilities"]
            self.assertGreaterEqual(len(probabilities), 1)
            self.assertAlmostEqual(
                sum(item["probability"] for item in probabilities), 1.0, places=9
            )

    def test_aliases_and_id_types(self) -> None:
        payload = {
            "allies": [
                {"champion": 57, "role": 0},
                {"champion": "MonkeyKing", "role": "jungle"},
                {"champion": "扭曲树精", "role": "middle"},
            ],
            "opponents": [
                {"champion": "145", "role": "BOTTOM"},
                {"champion": "Soraka", "role": "UTILITY"},
            ],
        }
        with self.assertRaises(dgm.InputError):
            # 57 and 扭曲树精 are both Maokai.
            self.model.analyze(payload)

        payload["allies"][2]["champion"] = "Karthus"
        result = self.model.analyze(payload)
        self.assertEqual(result["draft"]["allies"][0]["name"], "Maokai")
        self.assertEqual(result["draft"]["allies"][1]["name"], "Wukong")
        self.assertEqual(result["draft"]["opponents"][0]["name"], "Kai'Sa")

    def test_chinese_name_resolves(self) -> None:
        result = self.model.analyze(
            {
                "allies": [{"champion": "扭曲树精", "role": "top"}],
                "opponents": [{"champion": "虚空之女", "role": "bottom"}],
            }
        )
        self.assertEqual(result["draft"]["allies"][0]["championKey"], "57")
        self.assertEqual(result["draft"]["opponents"][0]["championKey"], "145")

    def test_role_to_champion_mapping(self) -> None:
        result = self.model.analyze(
            {
                "allies": {
                    "top": "Maokai",
                    "jungle": "Viego",
                    "middle": "Karthus",
                    "bottom": "Kalista",
                    "support": "Thresh",
                },
                "opponents": {
                    "TOP": "Camille",
                    "JUNGLE": "Lee Sin",
                    "MIDDLE": "Seraphine",
                    "BOTTOM": "Kai'Sa",
                    "UTILITY": "Soraka",
                },
            }
        )
        self.assertEqual(
            result["prediction"]["allyWinrateText"],
            self.baseline["prediction"]["allyWinrateText"],
        )

    def test_suggestions_fill_open_roles_and_sort(self) -> None:
        result = self.model.analyze(
            {
                "allies": {
                    "top": "Maokai",
                    "jungle": "Viego",
                    "middle": "Karthus",
                },
                "opponents": {"top": "Camille", "jungle": "Lee Sin"},
                "suggestions": 4,
            }
        )
        for side, open_roles in (("allies", {3, 4}), ("opponents", {2, 3, 4})):
            suggestions = result["suggestions"][side]
            self.assertEqual(len(suggestions), 4)
            self.assertTrue(all(item["role"] in open_roles for item in suggestions))
            winrates = [item["winrate"] for item in suggestions]
            self.assertEqual(winrates, sorted(winrates, reverse=True))

    def test_ignore_champion_winrates(self) -> None:
        result = self.model.analyze(
            {**FULL_DRAFT, "ignoreChampionWinrates": True}
        )
        self.assertEqual(
            result["prediction"]["ally"]["championWinrateText"], "50.00"
        )
        self.assertNotEqual(
            result["prediction"]["allyWinrateText"],
            self.baseline["prediction"]["allyWinrateText"],
        )

    def test_hover_champions_can_be_excluded_without_losing_board_state(self) -> None:
        base = {
            "allies": [{"champion": "Viego", "role": "jungle"}],
            "opponents": [{"champion": "Camille", "role": "top"}],
        }
        with_hover = [
            {"champion": "Maokai", "role": "top", "hover": True},
            *base["allies"],
        ]
        excluded = self.model.analyze(
            {**base, "allies": with_hover, "analyzeHovers": False}
        )
        without_hover = self.model.analyze(base)

        self.assertEqual(
            excluded["prediction"]["allyWinrateText"],
            without_hover["prediction"]["allyWinrateText"],
        )
        self.assertEqual(
            excluded["prediction"]["opponentWinrateText"],
            without_hover["prediction"]["opponentWinrateText"],
        )
        self.assertTrue(excluded["draft"]["allies"][0]["hover"])
        self.assertEqual(excluded["draft"]["allies"][0]["roleName"], "Top")

        included = self.model.analyze(
            {**base, "allies": with_hover, "analyzeHovers": True}
        )
        self.assertTrue(included["model"]["config"]["analyzeHovers"])
        self.assertEqual(included["draft"]["allies"][0]["roleName"], "Top")

    def test_risk_level_and_prior_override(self) -> None:
        very_high = self.model.analyze({**FULL_DRAFT, "riskLevel": "very-high"})
        self.assertEqual(very_high["model"]["config"]["priorGames"], 250)
        override = self.model.analyze({**FULL_DRAFT, "priorGames": 1234})
        self.assertEqual(override["model"]["config"]["priorGames"], 1234)

    def test_empty_teams_is_fifty_percent(self) -> None:
        result = self.model.analyze({})
        self.assertEqual(result["prediction"]["allyWinrateText"], "50.00")
        self.assertEqual(result["prediction"]["opponentWinrateText"], "50.00")

    def test_rejections(self) -> None:
        cases = [
            # Unknown champion.
            {"allies": [{"champion": "Not A Champion"}]},
            # Duplicate champion.
            {
                "allies": [
                    {"champion": "Maokai"},
                    {"champion": "Maokai"},
                ]
            },
            # Same champion on both teams.
            {
                "allies": [{"champion": "Maokai"}],
                "opponents": [{"champion": "57"}],
            },
            # Duplicate explicit role.
            {
                "allies": [
                    {"champion": "Maokai", "role": "top"},
                    {"champion": "Viego", "role": "top"},
                ]
            },
            # More than five champions.
            {
                "allies": [
                    {"champion": "Maokai"},
                    {"champion": "Viego"},
                    {"champion": "Karthus"},
                    {"champion": "Kalista"},
                    {"champion": "Thresh"},
                    {"champion": "Soraka"},
                ]
            },
            # Unknown role.
            {"allies": [{"champion": "Maokai", "role": "roam"}]},
        ]
        for payload in cases:
            with self.subTest(payload=payload):
                with self.assertRaises(dgm.InputError):
                    self.model.analyze(payload)

    def test_output_is_json_serializable(self) -> None:
        import json

        text = json.dumps(
            self.baseline, ensure_ascii=False, allow_nan=False
        )
        self.assertEqual(
            json.loads(text)["prediction"]["allyWinrateText"],
            self.baseline["prediction"]["allyWinrateText"],
        )

    def test_display_rounding_matches_to_fixed(self) -> None:
        # 53.485... is displayed with JS toFixed-style rounding.
        self.assertEqual(dgm.percent_text(0.53485), "53.49")
        self.assertEqual(dgm.percent_text(0.53484), "53.48")
        self.assertEqual(dgm.percent_text(float("nan")), "NaN")

    def test_ban_suggestions_against_open_enemy_roles(self) -> None:
        payload = {
            "allies": {"middle": "Karthus"},
            "opponents": {"top": "Camille", "jungle": "Lee Sin"},
            "bans": ["Thresh"],
            "suggestions": 1000,
            "banSuggestions": 1000,
        }
        result = self.model.analyze(payload)
        bans = result["banSuggestions"]["allies"]
        self.assertGreater(len(bans), 10)
        unavailable = {"412", "30", "164", "64"}  # Thresh, Karthus, Camille, Lee Sin
        self.assertFalse(unavailable & {item["championKey"] for item in bans})
        scores = [item["score"] for item in bans]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for item in bans:
            self.assertTrue(item["threats"])
            # The opponent already has a top laner and a jungler.
            self.assertTrue(all(threat["role"] in (2, 3, 4) for threat in item["threats"]))
        # Banned champions stay in the pick suggestions, flagged.
        thresh = [item for item in result["suggestions"]["allies"] if item["championKey"] == "412"]
        self.assertTrue(thresh)
        self.assertTrue(all(item["banned"] for item in thresh))

        support_only = self.model.analyze({**payload, "banRole": "support"})
        support_bans = support_only["banSuggestions"]["allies"]
        self.assertTrue(support_bans)
        self.assertTrue(
            all([threat["role"] for threat in item["threats"]] == [4] for item in support_bans)
        )
        self.assertEqual(support_only["model"]["config"]["banRole"], 4)
        with self.assertRaises(dgm.InputError):
            self.model.analyze({**payload, "banRole": "roam"})

    def test_replacing_leaves_the_selected_champion_out_of_suggestions(self) -> None:
        payload = {
            "allies": {"middle": "Karthus", "jungle": "Viego"},
            "opponents": {"top": "Camille"},
            "suggestions": 1000,
        }
        plain = self.model.analyze(payload)
        self.assertNotIn(2, {item["role"] for item in plain["suggestions"]["allies"]})

        result = self.model.analyze(
            {**payload, "replacing": {"team": "allies", "champion": "Karthus"}}
        )
        self.assertEqual(result["draft"]["replacing"]["championKey"], "30")
        self.assertEqual(
            result["prediction"]["allyWinrate"], plain["prediction"]["allyWinrate"]
        )
        karthus_mid = next(
            item
            for item in result["suggestions"]["allies"]
            if item["championKey"] == "30" and item["role"] == 2
        )
        # Re-picking the replaced champion reproduces the current draft.
        self.assertAlmostEqual(
            karthus_mid["winrate"], plain["prediction"]["allyWinrate"], places=12
        )

        for replacing in (
            {"team": "allies", "champion": "Camille"},
            {"team": "nobody", "champion": "Karthus"},
            {"team": "allies"},
            "Karthus",
        ):
            with self.subTest(replacing=replacing):
                with self.assertRaises(dgm.InputError):
                    self.model.analyze({**payload, "replacing": replacing})


def _ban(champion_key: str, role: int, winrate: float) -> dict:
    return {"championKey": champion_key, "role": role, "winrate": winrate}


class BanSuggestionTests(unittest.TestCase):
    """Ports of DraftGap's packages/core/src/draft/bans.test.ts."""

    @staticmethod
    def rank(games_by_champion, suggestions, unavailable=(), role=None):
        def games(champion_key: str, champion_role: int) -> float:
            return games_by_champion.get(champion_key, {}).get(champion_role, 0)

        return dgm.ban_suggestions(suggestions, set(unavailable), games, role)

    def test_weighs_winrate_delta_by_pickrate(self) -> None:
        first, second = self.rank(
            {"a": {2: 750}, "b": {2: 250}},
            [_ban("a", 2, 0.52), _ban("b", 2, 0.48)],
        )
        self.assertAlmostEqual(first["threats"][0]["probability"], 0.75)
        self.assertAlmostEqual(first["threats"][0]["delta"], 0.01)
        self.assertAlmostEqual(first["score"], 0.75 * 0.01)
        self.assertAlmostEqual(second["threats"][0]["threat"], 0.25 * -0.03)
        self.assertEqual(second["score"], 0)

    def test_renormalizes_probabilities_without_unavailable_champions(self) -> None:
        bans = self.rank(
            {"a": {0: 500}, "b": {0: 500}},
            [_ban("a", 0, 0.55), _ban("b", 0, 0.5)],
            unavailable=["a"],
        )
        self.assertEqual([item["championKey"] for item in bans], ["b"])
        self.assertAlmostEqual(bans[0]["threats"][0]["probability"], 1)

    def test_only_lists_roles_with_a_meaningful_threat_but_scores_all(self) -> None:
        flex = self.rank(
            {"flex": {2: 1000, 0: 1}, "mid": {2: 1000}, "top": {0: 1000}},
            [
                _ban("flex", 2, 0.55),
                _ban("mid", 2, 0.5),
                _ban("flex", 0, 0.52),
                _ban("top", 0, 0.5),
            ],
        )[0]
        self.assertEqual([threat["role"] for threat in flex["threats"]], [2])
        self.assertGreater(flex["score"], flex["threats"][0]["threat"])

    def test_ranks_strong_popular_champions_over_strong_rare_champions(self) -> None:
        games = {"popular": {2: 1000}, "pocket": {2: 20}, "counter": {2: 500}, "filler": {2: 1000}}
        bans = self.rank(
            games,
            [_ban("popular", 2, 0.53), _ban("pocket", 2, 0.56), _ban("filler", 2, 0.49)],
        )
        self.assertEqual(bans[0]["championKey"], "popular")
        bans = self.rank(
            games,
            [_ban("popular", 2, 0.5), _ban("counter", 2, 0.58), _ban("filler", 2, 0.49)],
        )
        self.assertEqual(bans[0]["championKey"], "counter")

    def test_filters_by_role(self) -> None:
        bans = self.rank(
            {"top": {0: 1000}, "mid": {2: 1000}, "mid2": {2: 1000}},
            [_ban("top", 0, 0.6), _ban("mid", 2, 0.52), _ban("mid2", 2, 0.5)],
            role=2,
        )
        self.assertEqual([item["championKey"] for item in bans], ["mid", "mid2"])


if __name__ == "__main__":
    unittest.main()
