import joblib
import nflreadpy as nfl
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import utils.firestore as firestore
import utils.general as g
import utils.sql_warehouse as db

MODEL_INPUT_FIELDS = [
    'papg_diff',
    'pfpg_diff',
    'rest_days_diff',
    'dom_rank_diff_point',
    'injury_diff_starters_out'
]

FIRESTORE_FIELDS = [
    "matchupId",
    "weekId",
    "awayTeamId",
    "homeTeamId",
    "awayTeamCode",
    "homeTeamCode",
    "projectedWinner",
    "projectionConfidence"
]

def run(override_season=None, override_week=None):
    """
    Runs model inferences on gold data.
    """

    season = override_season if override_season is not None else nfl.get_current_season()
    week = override_week if override_week is not None else nfl.get_current_week()

    # retrieve games without predictions
    gold_games = db.read_df_from_warehouse("etl_gold_games_v1")
    gold_games = gold_games[gold_games["projectedWinner"] is None]

    # load joblib file from unity catalog volume
    model = joblib.load("/Volumes/workspace/default/models/skybang_v1.pkl")

    # run predictions for new data
    for i, game in gold_games.iterrows():
        model_input = pd.DataFrame([game[MODEL_INPUT_FIELDS]])

        prb = model.predict_proba(model_input)[0][0]

        game["projectedWinner"] = "home" if prb > 0.5 else "away"
        game["projectionCorrect"] = prb 

    # save predictions to SQL Warehouse
    db.replace_items_in_warehouse_table(gold_games, "etl_gold_games_v1", "matchupId")

    # save predictions as new Firestore matchup records
    firestore_matchups = gold_games[FIRESTORE_FIELDS]
    firestore.batch_create(firestore_matchups, "matchups")

    # update currentWeekId in Firestore settings record
    settings = firestore.get_collection_docs('settings').loc[0]
    settings['currentWeekId'] = g.get_week_id(season, week)
    firestore.update_one('settings', settings["id"], settings.to_dict())