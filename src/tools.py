import numpy as np
import pandas as pd

def filterTeam(df, team):

    """Select a team's matches and convert them to a team-centric format.

    Keeps every match where the team played, home or away, and rewrites the
    Home/Away columns from the team's own point of view. The full-time result
    is converted from H/D/A to W/D/L for that team.

    Args:
        df (pandas.DataFrame): Raw match data. Must contain the columns
            'MatchDate', 'HomeTeam', 'AwayTeam', 'HomeElo', 'AwayElo',
            'Form3Home', 'Form3Away', 'Form5Home', 'Form5Away', 'HTHome',
            'HTAway', 'OddHome', 'OddDraw', 'OddAway' and 'FTResult'
            ('H', 'D' or 'A').
        team (str): Team name, spelled exactly as in the data
            (for example "Aston Villa").

    Returns:
        pandas.DataFrame: A team-centric view of the matches, with the following columns:

        - Date: match date (from 'MatchDate').
        - isHome: 1 if the team played at home, 0 if away.
        - TeamElo: Elo rating of the team.
        - OpponentElo: Elo rating of the opponent.
        - Form3Team: Team form over the last 3 matches.
        - Form3Opponent: Opponent form over the last 3 matches.
        - Form5Team: Team form over the last 5 matches.
        - Form5Opponent: Opponent form over the last 5 matches.
        - HTTeam: half-time goals for the team
        - HTOpponent: half-time goals for the opponent.
        - OddTeam: bookmaker odds for a win by the team.
        - OddOpponent: bookmaker odds for a win by the opponent.
        - OddDraw: bookmaker odds for a draw.
        - Result: 'W' (win), 'D' (draw) or 'L' (loss) for the team.

    Example:
        >>> villa = filterTeam(df, "Aston Villa")
    """

    filtered = df.loc[(df['HomeTeam']==team) | (df['AwayTeam']==team)].copy()

    home = filtered['HomeTeam'] == team
    as_home = filtered['FTResult'].map({'H': 'W', 'D': 'D', 'A': 'L'})
    as_away = filtered['FTResult'].map({'H': 'L', 'D': 'D', 'A': 'W'})

    result = np.where(home, as_home, as_away)

    processed = pd.DataFrame({
        'Date':          pd.to_datetime(filtered['MatchDate']).to_numpy(),
        'isHome':        home.astype(int).to_numpy(),
        'TeamElo':       np.where(home, filtered['HomeElo'],   filtered['AwayElo']),
        'OpponentElo':   np.where(home, filtered['AwayElo'],   filtered['HomeElo']),
        'Form3Team':     np.where(home, filtered['Form3Home'], filtered['Form3Away']),
        'Form3Opponent': np.where(home, filtered['Form3Away'], filtered['Form3Home']),
        'Form5Team':     np.where(home, filtered['Form5Home'], filtered['Form5Away']),
        'Form5Opponent': np.where(home, filtered['Form5Away'], filtered['Form5Home']),
        'HTTeam':        np.where(home, filtered['HTHome'],    filtered['HTAway']),
        'HTOpponent':    np.where(home, filtered['HTAway'],    filtered['HTHome']),
        'OddTeam':       np.where(home, filtered['OddHome'],   filtered['OddAway']),
        'OddOpponent':   np.where(home, filtered['OddAway'],   filtered['OddHome']),
        'OddDraw':       filtered['OddDraw'].to_numpy(),
        'Result':        result,
    })

    return processed


def split(df, cutoff_date):

    """Split a match dataframe into training and test sets by date.

    Matches before the cutoff date go to the training set, and matches on or
    after it go to the test set. The rows are not shuffled.

    Args:
        df (pandas.DataFrame): Data with a datetime 'Date' column.
        cutoff_date (str): Cutoff date such as "2022-07-01".

    Returns:
        tuple: (train, test), both pandas.DataFrames.

    Example:
        >>> train, test = split(VillaGames, "2023-07-01")
    """

    train = df[df['Date'] < cutoff_date].copy()
    test = df[df['Date'] >= cutoff_date].copy()

    return train, test