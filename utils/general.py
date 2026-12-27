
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