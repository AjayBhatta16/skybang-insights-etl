import nflreadpy as nfl
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import utils.firestore as firestore
import utils.general as g
import utils.sql_warehouse as db

def run(override_season=None):
    """
    Fetches completed games data from the NFL API and stores it in the database.
    """

    season = override_season if override_season is not None else nfl.get_current_season()

    # fetch data from nflverse
    bronze_games = nfl.load_schedules(season).to_pandas()

    # retrieve incomplete games from gold data
    gold_games = db.read_df_from_warehouse("etl_gold_games_v1")
    incomplete_gold_games = gold_games[gold_games['projectionCorrect'].isna()]

    # populate projectionCorrect column for games where a final score is now available
    updated_games = pd.DataFrame(columns=gold_games.columns)

    for _, game in incomplete_gold_games.iterrows():
        week = int(game['weekId'].split('_')[1])

        bronze_game = bronze_games[
            (bronze_games['home_team'] == game['homeTeamCode'])
            & (bronze_games['away_team'] == game['awayTeamCode'])
            & (bronze_games['week'] == week)
        ].iloc[0]

        if bronze_game['home_score'] is not None:
            winner = get_winner(bronze_game)
            game['projectionCorrect'] = (winner == game['projectedWinner'])
            updated_games = pd.concat([updated_games, pd.DataFrame([game])], ignore_index=True)

    # update games in SQL warehouse
    if updated_games.empty:
        return

    db.replace_items_in_warehouse_table(updated_games, 'etl_gold_games_v1', 'matchupId')

    # update games in Firestore
    firestore.batch_update(updated_games, 'matchups', 'matchupId')


def get_winner(game):
    diff = game['home_score'] - game['away_score']

    if diff > 0:
        return 'home'

    if diff < 0:
        return 'away'

    return 'tie'