import math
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
    bronze_games_df = db.read_df_from_warehouse("etl_bronze_games_v1")
    silver_dominance_scores_df = db.read_df_from_warehouse("etl_silver_dominance_scores_v1")
    silver_injuries_df = db.read_df_from_warehouse("etl_silver_injuries_v1")

    previous_games = bronze_games_df.copy()[(bronze_games_df['week'] < week) 
                                     & (bronze_games_df['season'] == season)]
    current_games = bronze_games_df.copy()[bronze_games_df['week'] == week]

    # read relevant firestore data
    gold_teams_df = firestore.get_collection_docs('teams')

    # assemble gold data
    gold_games_df = assemble_gold_data(current_games, silver_dominance_scores_df, 
                                       silver_injuries_df, gold_teams_df, previous_games)

    # save gold data to warehouse
    db.append_to_warehouse_table(gold_games_df, "etl_gold_games_v1")

def assemble_gold_data(current_games, dominance_scores, injuries, firestore_teams, previous_games):
    gold_games = pd.DataFrame(
        columns=[
            'pfpg_diff', 'papg_diff', 'rest_days_diff', 'dom_rank_diff_point',
            'injury_diff_starters_out', 'matchupId', 'weekId', 'awayTeamId', 'homeTeamId',
            'awayTeamCode', 'homeTeamCode'
        ]
    )

    for i, bronze_game in current_games.iterrows():
        gold_game = {}

        gold_game['awayTeamCode'] = g.get_team_code(bronze_game['away_team'])
        gold_game['homeTeamCode'] = g.get_team_code(bronze_game['home_team'])
        gold_game['awayTeamId'] = get_team_guid(bronze_game['away_team'], firestore_teams)
        gold_game['homeTeamId'] = get_team_guid(bronze_game['home_team'], firestore_teams)
        gold_game['weekId'] = g.get_week_id(bronze_game['season'], bronze_game['week'])
        gold_game['matchupId'] = g.get_matchup_id(gold_game['weekId'], bronze_game['away_team'],
                                                  bronze_game['home_team'])
        gold_game['rest_days_diff'] = bronze_game['home_rest'] - bronze_game['away_rest']
        gold_game['dom_rank_diff_point'] = get_dom_rank_diff(bronze_game, dominance_scores)
        gold_game['injury_diff_starters_out'] = get_injury_diff_starters_out(bronze_game, injuries)

        pfpg_diff, papg_diff = get_scoring_diffs(bronze_game, previous_games)

        gold_game['pfpg_diff'] = 0 if math.isnan(pfpg_diff) else pfpg_diff
        gold_game['papg_diff'] = 0 if math.isnan(papg_diff) else papg_diff

        gold_games = pd.concat([gold_games, pd.DataFrame([gold_game])], ignore_index=True)

    return gold_games


def get_team_guid(team_code: str, teams: pd.DataFrame) -> str:
    team_code = g.get_team_code(team_code)

    try:
        return teams[teams['teamCode'] == team_code].iloc[0]['teamId']
    except:
        raise ValueError(f"Invalid Team Code: {team_code}")


def get_scoring_diffs(game: dict, previous_games: pd.DataFrame) -> tuple:
    home_team_previous_home_games = previous_games[
        (previous_games['season'] == game['season']) & 
        (previous_games['week'] < game['week']) & 
        (previous_games['home_team'] == game['home_team'])
    ].copy()

    home_team_previous_home_games.loc[:, 'pf'] = home_team_previous_home_games['home_score']
    home_team_previous_home_games.loc[:, 'pa'] = home_team_previous_home_games['away_score']
    
    home_team_previous_away_games = previous_games[
        (previous_games['season'] == game['season']) & 
        (previous_games['week'] < game['week']) & 
        (previous_games['away_team'] == game['home_team'])
    ].copy()

    home_team_previous_away_games.loc[:, 'pf'] = home_team_previous_away_games['away_score']
    home_team_previous_away_games.loc[:, 'pa'] = home_team_previous_away_games['home_score']

    home_team_all_previous_games = pd.concat([
        home_team_previous_home_games[['pf', 'pa', 'week']], home_team_previous_away_games[['pf', 'pa', 'week']]
    ]).copy()

    home_team_all_previous_games.loc[:, 'win'] = home_team_all_previous_games.apply(
        lambda x: g.get_outcome_score(x['pf'], x['pa']), axis=1
    )

    home_pfpg = home_team_all_previous_games['pf'].mean()
    home_papg = home_team_all_previous_games['pa'].mean()

    away_team_previous_away_games = previous_games[
        (previous_games['season'] == game['season']) & 
        (previous_games['week'] < game['week']) & 
        (previous_games['away_team'] == game['away_team'])
    ].copy()

    away_team_previous_away_games.loc[:, 'pf'] = away_team_previous_away_games['away_score']
    away_team_previous_away_games.loc[:, 'pa'] = away_team_previous_away_games['away_score']
    
    away_team_previous_away_games = previous_games[
        (previous_games['season'] == game['season']) & 
        (previous_games['week'] < game['week']) & 
        (previous_games['away_team'] == game['away_team'])
    ].copy()

    away_team_previous_away_games.loc[:, 'pf'] = away_team_previous_away_games['away_score']
    away_team_previous_away_games.loc[:, 'pa'] = away_team_previous_away_games['away_score']

    away_team_all_previous_games = pd.concat([
        away_team_previous_away_games[['pf', 'pa', 'week']], away_team_previous_away_games[['pf', 'pa', 'week']]
    ]).copy()

    away_team_all_previous_games.loc[:, 'win'] = away_team_all_previous_games.apply(
        lambda x: g.get_outcome_score(x['pf'], x['pa']), axis=1
    )

    away_pfpg = away_team_all_previous_games['pf'].mean()
    away_papg = away_team_all_previous_games['pa'].mean()

    return (home_pfpg - away_pfpg, home_papg - away_papg)


def get_dom_rank_diff(game: dict, dominance_scores: pd.DataFrame) -> int:
    if game['week'] == 1:
        return 0

    scores = dominance_scores[
        (dominance_scores['season'] == game['season'])
        & (dominance_scores['week'] == game['week'])]

    home_score = scores[scores['team'] == g.get_team_code(game['home_team'])].iloc[0]['score']
    away_score = scores[scores['team'] == g.get_team_code(game['away_team'])].iloc[0]['score']

    return home_score - away_score


def get_injury_diff_starters_out(game: dict, injuries: pd.DataFrame) -> int:
    home_team_injuries = injuries[
        (injuries['season'] == game['season']) & 
        (injuries['team'] == g.get_team_code(game['home_team'])) &
        (injuries['week'] == game['week']) &
        (injuries['status'] != None)
    ]

    away_team_injuries = injuries[
        (injuries['season'] == game['season']) & 
        (injuries['team'] == g.get_team_code(game['away_team'])) &
        (injuries['week'] == game['week']) &
        (injuries['status'] != None)
    ]

    home_starters_out = len(
        home_team_injuries[
            (home_team_injuries['status'] == 'Out') &
            (home_team_injuries['depth_position'] == 1)
        ]
    )

    away_starters_out = len(
        away_team_injuries[
            (away_team_injuries['status'] == 'Out') &
            (away_team_injuries['depth_position'] == 1)
        ]
    )

    return home_starters_out - away_starters_out