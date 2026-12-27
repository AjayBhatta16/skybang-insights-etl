import nflreadpy as nfl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import utils.sql_warehouse as db

def ingest_bronze_data(override_season=None, override_week=None):
    """
    Ingests bronze data into the database.
    """
    
    season = override_season if override_season is not None else nfl.get_current_season()
    week = override_week if override_week is not None else nfl.get_current_week()

    # fetch data from nflverse
    games = nfl.load_schedules(season)
    teams = nfl.load_team_stats(season)
    injuries = nfl.load_injuries(season)
    rosters = nfl.load_rosters(season)
    snap_counts = nfl.load_snap_counts(season)
    depth_charts = nfl.load_depth_charts(season)

    # filter by week if needed
    games = games.filter(games['week'] == week)
    teams = teams.filter(teams['week'] == week)
    injuries = injuries.filter(injuries['week'] == week)
    rosters = rosters.filter(rosters['week'] == week)
    snap_counts = snap_counts.filter(snap_counts['week'] == week)

    # TODO: short circuit during off season to avoid unnecessary data ingestion

    # convert to pandas DataFrames
    games_df = games.toPandas()
    teams_df = teams.toPandas()
    injuries_df = injuries.toPandas()
    rosters_df = rosters.toPandas()
    snap_counts_df = snap_counts.toPandas()
    depth_charts_df = depth_charts.toPandas()

    # save to SQL warehouse
    # Note: teams df is replaced because it contains cumulative stats
    # Note: depth charts df is replaced because it can't be filtered based on week
    # Note: other dfs are appended because they will be used for downstream cumulative stats
    db.append_to_warehouse_table(games_df, "etl_bronze_games_v1")
    db.replace_warehouse_table(teams_df, "etl_bronze_teams_v1")
    db.append_to_warehouse_table(injuries_df, "etl_bronze_injuries_v1")
    db.append_to_warehouse_table(rosters_df, "etl_bronze_rosters_v1")
    db.append_to_warehouse_table(snap_counts_df, "etl_bronze_snap_counts_v1")
    db.replace_warehouse_table(depth_charts_df, "etl_bronze_depth_charts_v1")