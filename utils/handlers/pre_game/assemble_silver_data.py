import nflreadpy as nfl
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import utils.dominance_matrix as dm
import utils.general as g
import utils.sql_warehouse as db

def run(override_season=None, override_week=None):
    """
    Assembles silver data from bronze data.
    """

    season = override_season if override_season is not None else nfl.get_current_season()
    week = override_week if override_week is not None else nfl.get_current_week()
    
    # Read relevant bronze tables
    bronze_games_df = db.read_df_from_warehouse("etl_bronze_games_v1")
    bronze_injuries_df = db.read_df_from_warehouse("etl_bronze_injuries_v1")
    bronze_depth_charts_df = db.read_df_from_warehouse("etl_bronze_depth_charts_v1")

    bronze_injuries_df = bronze_injuries_df[bronze_injuries_df['week'] == week]

    # convert to pandas
    bronze_games_df = bronze_games_df.to_pandas()
    bronze_injuries_df = bronze_injuries_df.to_pandas()
    bronze_depth_charts_df = bronze_depth_charts_df.to_pandas()

    # Assemble silver tables
    silver_injuries_df = assemble_silver_injuries(bronze_injuries_df, bronze_depth_charts_df)
    silver_dominance_scores_df = assemble_dominance_scores(bronze_games_df)

    # Save silver tables to warehouse
    db.append_to_warehouse_table(silver_injuries_df, "etl_silver_injuries_v1")
    db.replace_warehouse_table(silver_dominance_scores_df, "etl_silver_dominance_scores_v1")
    

def assemble_silver_injuries(injuries_df, depth_charts_df):
    silver_injuries = pd.DataFrame(
        columns=['season', 'week', 'player', 'status', 'team', 'depth_position']
    )

    for i, row in injuries_df.iterrows():
        injury = {
            'season': row['season'],
            'week': row['week'],
            'player': row['full_name'],
            'status': row['report_status'],
            'team': g.get_team_code(row['team'])
        }

        player_depth_chart = depth_charts_df[
            (depth_charts_df['season'] == row['season']) &
            (depth_charts_df['team'] == row['team']) &
            (depth_charts_df['player_name'] == row['full_name'])
        ]
    
        if not player_depth_chart.empty:
            injury['depth_position'] = int(player_depth_chart['pos_rank'].iloc[0])

        silver_injuries = pd.concat([silver_injuries, pd.DataFrame([injury])], ignore_index=True)

    return silver_injuries

def assemble_dominance_scores(games_df):
    dom_matrix = dm.assemble_point_weighted_dominance_matrix(games_df)
    return dm.calculate_power_rankings(dom_matrix, games_df)