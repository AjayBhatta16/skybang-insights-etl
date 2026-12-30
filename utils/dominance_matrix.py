import numpy as np
import pandas as pd

from . import general as g


def assemble_point_weighted_dominance_matrix(games: pd.DataFrame) -> np.ndarray:
    """
    Assembles a point-weighted dominance matrix from the given games DataFrame.
    """
    week = games['week'].max()
    previous_games = games.copy()[games['week'] < week]

    dom_matrix = np.zeros((len(g.ALL_TEAMS), len(g.ALL_TEAMS)))

    # populate matrix with all available games
    for i, row in previous_games.iterrows():
      if row['home_score'] is None or row['away_score'] is None:
         continue
      
      home_team = g.get_team_code(row['home_team'])
      away_team = g.get_team_code(row['away_team'])
      home_idx = g.get_team_idx(home_team)
      away_idx = g.get_team_idx(away_team)
      if row['home_score'] > row['away_score']:
        dom_matrix[home_idx][away_idx] += row['home_score'] - row['away_score']
      elif row['away_score'] > row['home_score']:
        dom_matrix[away_idx][home_idx] += row['away_score'] - row['home_score']
      elif row['home_score'] == row['away_score']:
        dom_matrix[home_idx][away_idx] += 0.5
        dom_matrix[away_idx][home_idx] += 0.5

    return dom_matrix


def calculate_power_rankings(dom_matrix: np.ndarray, games: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates power rankings based on the given dominance matrix and games DataFrame.
    """
    season = games['season'].max()
    week = games['week'].max()

    # calculate team scores
    dom_matrix_squared = dom_matrix @ dom_matrix
    sig_w = dom_matrix.sum(axis=1) + dom_matrix_squared.sum(axis=1)

    dom_matrix_transposed = dom_matrix.T
    dom_matrix_transposed_squared = dom_matrix_transposed @ dom_matrix_transposed
    sig_l = dom_matrix_transposed.sum(axis=1) + dom_matrix_transposed_squared.sum(axis=1)

    num_games_played = [
        len(
            games[
                (games['season'] == season) & 
                (games['week'] < week) & 
                ((games['home_team'].apply(g.get_team_code) == team) | (games['away_team'].apply(g.get_team_code) == team))
            ]
        ) for team in g.ALL_TEAMS]
    score = (sig_w - sig_l) / num_games_played

    # create weekly score dicts
    score_rows = []
    for i, team in enumerate(g.ALL_TEAMS):
      score_rows.append({
          'season': season,
          'week': week,
          'team': team,
          'score': 0 if score[i] is 'nan' else score[i],
          'type': 'point-weighted'
      })

    score_rows.sort(key=lambda x: x['score'], reverse=True)
    for i, row in enumerate(score_rows):
        row['rank'] = i + 1

    return pd.DataFrame(score_rows)