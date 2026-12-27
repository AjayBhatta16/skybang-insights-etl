import nflreadpy as nfl
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import utils.firestore as firestore
import utils.general as g
import utils.sql_warehouse as db

def run(override_season=None, override_week=None):
    """
    Assembles gold data from silver & bronze data.
    """

    season = override_season if override_season is not None else nfl.get_current_season()
    week = override_week if override_week is not None else nfl.get_current_week()

    # read relevant silver & bronze data
    bronze_games_df = db.read_warehouse_table("etl_bronze_games_v1")
    silver_dominance_scores_df = db.read_warehouse_table("etl_silver_dominance_scores_v1")
    silver_injuries_df = db.read_df_from_warehouse("etl_silver_injuries_v1")

    bronze_games_df = bronze_games_df[bronze_games_df['week'] == week]

    # read relevant firestore data
    gold_teams_df = firestore.get_collection_docs('teams')

    # assemble gold data
    gold_games_df = assemble_gold_data(bronze_games_df, silver_dominance_scores_df, 
                                       silver_injuries_df, gold_teams_df)

    # save gold data to warehouse
    db.append_to_warehouse_table(gold_games_df, "etl_gold_games_v1")

def assemble_gold_data(bronze_games, dominance_scores, injuries, firestore_teams):
    gold_games = pd.DataFrame(
        columns=[
            'pfpg_diff', 'papg_diff', 'rest_days_diff', 'dom_rank_diff_point',
            'injury_diff_starters_out', 'matchupId', 'weekId', 'awayTeamId', 'homeTeamId',
            'awayTeamCode', 'homeTeamCode'
        ]
    )

    for i, bronze_game in bronze_games.iterrow():
        gold_game = {}

        gold_game['awayTeamCode'] = bronze_game['away_team']
        gold_game['homeTeamCode'] = bronze_game['home_team']
        gold_game['awayTeamId'] = get_team_guid(bronze_game['away_team'], firestore_teams)
        gold_game['homeTeamId'] = get_team_guid(bronze_game['home_team'], firestore_teams)
        gold_game['weekId'] = g.get_week_id(bronze_game['season'], bronze_game['week'])
        gold_game['matchupId'] = g.get_matchup_id(gold_game['weekId'], bronze_game['away_team'],
                                                  bronze_game['home_team'])
        gold_game['rest_days_diff'] = bronze_game['home_rest'] - bronze_game['away_rest']
        gold_game['dom_rank_diff_point'] = get_dom_rank_diff(bronze_game, dominance_scores)
        gold_game['injury_diff_starters_out'] = get_injury_diff_starters_out(bronze_game, injuries)
        

        gold_games = pd.concat([gold_games, pd.DataFrame([gold_game])], ignore_index=True)

    return gold_games


def get_team_guid(team_code: str, teams: pd.DataFrame) -> str:
    return teams[teams['teamCode'] == team_code]['teamId']


def get_dom_rank_diff(game: dict, dominance_scores: pd.DataFrame) -> int:
    scores = dominance_scores[
        dominance_scores['season'] == game['season']
        & dominance_scores['week'] == game['week']]

    home_score = scores[scores['team'] == game['home_team']]
    away_score = scores[scores['team'] == game['away_team']]

    return home_score - away_score


def get_injury_diff_starters_out(game: dict, injuries: pd.DataFrame) -> int:
    home_team_injuries = injuries[
        (injuries['season'] == game['season']) & 
        (injuries['team'] == game['home_team']) &
        (injuries['week'] == game['week']) &
        (injuries['status'] != None)
    ]

    away_team_injuries = injuries[
        (injuries['season'] == game['season']) & 
        (injuries['team'] == game['away_team']) &
        (injuries['week'] == game['week']) &
        (injuries['status'] != None)
    ]

    home_starters_out = len(
        home_team_injuries[
            (home_team_injuries['report_status'] == 'Out') &
            (home_team_injuries['depth_position'] == 1)
        ]
    )

    away_starters_out = len(
        away_team_injuries[
            (away_team_injuries['report_status'] == 'Out') &
            (away_team_injuries['depth_position'] == 1)
        ]
    )

    return home_starters_out - away_starters_out