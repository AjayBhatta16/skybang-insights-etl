
def get_season(week_id):
    return week_id.split("_")[0]


def get_week(week_id):
    return week_id.split("_")[1]


def get_week_id(season, week):
    reg_season_weeks = 18 if season >= 2021 else 17

    if week <= reg_season_weeks:
        return f"{season}_{week}"

    playoff_week = week - reg_season_weeks

    if playoff_week == 1:
        return f"{season}_WC"

    if playoff_week == 2:
        return f"{season}_DIV"

    if playoff_week == 3:
        return f"{season}_CONF"

    if playoff_week == 4:
        return f"{season}_PB"

    if playoff_week == 5:
        return f"{season}_SB"


def get_matchup_id(week_id, away_team_code, home_team_code):
    return f"{week_id}_{away_team_code}_{home_team_code}"


ALL_TEAMS = [
    'ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE', 'DAL',
    'DEN', 'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC', 'LAC', 'LAR', 'LV',
    'MIA', 'MIN', 'NE', 'NO', 'NYG', 'NYJ', 'PHI', 'PIT', 'SEA', 'SF', 'TB', 'TEN', 'WAS'
]

def get_team_code(region_code):
    if region_code == 'LA' or region_code == 'STL':
        return 'LAR'
    if region_code == 'SD':
        return 'LAC'
    if region_code == 'OAK':
        return 'LV'
    return region_code

def get_team_idx(team):
    return ALL_TEAMS.index(team)


def get_outcome_score(home_score, away_score):
    return 1 if home_score > away_score else 0 if home_score < away_score else 0.5