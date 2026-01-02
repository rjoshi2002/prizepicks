"""
Basketball Player Props Odds Scraper
Fetches player prop odds from multiple sportsbooks and exports to CSV
"""

import requests
import pandas as pd
from datetime import datetime
import os
from typing import Dict, List
import time

# API Configuration
API_KEY = os.getenv('ODDS_API_KEY', 'YOUR_API_KEY_HERE')
BASE_URL = 'https://api.the-odds-api.com/v4'

# Sportsbooks to track
BOOKMAKERS = [
    'fanduel',
    'draftkings',
    'williamhill_us',  # Caesars
    'betmgm',
    'pinnacle'
]

# Player prop markets to fetch
PLAYER_PROP_MARKETS = [
    'player_points',
    'player_rebounds',
    'player_assists',
    'player_threes',
    'player_blocks',
    'player_steals',
    'player_turnovers',
    'player_points_rebounds_assists',
    'player_points_rebounds',
    'player_points_assists',
    'player_rebounds_assists'
]


def fetch_nba_games() -> List[Dict]:
    """Fetch upcoming NBA games"""
    url = f'{BASE_URL}/sports/basketball_nba/events'
    params = {
        'apiKey': API_KEY,
        'dateFormat': 'iso'
    }

    print("Fetching NBA games...")
    response = requests.get(url, params=params)

    if response.status_code != 200:
        print(f"Error fetching games: {response.status_code}")
        print(response.text)
        return []

    games = response.json()
    print(f"Found {len(games)} upcoming NBA games")
    return games


def fetch_player_props(event_id: str, market: str) -> Dict:
    """Fetch player props for a specific game and market"""
    url = f'{BASE_URL}/sports/basketball_nba/events/{event_id}/odds'
    params = {
        'apiKey': API_KEY,
        'regions': 'us',
        'markets': market,
        'oddsFormat': 'american',
        'dateFormat': 'iso'
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        print(f"Error fetching {market} for event {event_id}: {response.status_code}")
        return None

    return response.json()


def parse_props_data(games: List[Dict], market: str) -> List[Dict]:
    """Parse player props data into structured format"""
    all_props = []

    for game in games:
        event_id = game['id']
        home_team = game['home_team']
        away_team = game['away_team']
        game_time = game['commence_time']

        print(f"Fetching {market} for {away_team} @ {home_team}...")

        props_data = fetch_player_props(event_id, market)
        if not props_data or 'bookmakers' not in props_data:
            continue

        # Organize props by player
        player_props = {}

        for bookmaker in props_data['bookmakers']:
            book_name = bookmaker['key']

            # Only include our target bookmakers
            if book_name not in BOOKMAKERS:
                continue

            for market_data in bookmaker['markets']:
                for outcome in market_data['outcomes']:
                    player_name = outcome['description']

                    # Initialize player entry if not exists
                    if player_name not in player_props:
                        player_props[player_name] = {
                            'player': player_name,
                            'game': f"{away_team} @ {home_team}",
                            'game_time': game_time,
                            'market': market,
                            'line': outcome.get('point', 'N/A'),
                        }

                    # Add bookmaker odds
                    bet_type = outcome['name']  # 'Over' or 'Under'
                    col_name = f"{book_name}_{bet_type.lower()}"
                    player_props[player_name][col_name] = outcome['price']

                    # Store the line (it should be consistent)
                    if outcome.get('point') is not None:
                        player_props[player_name]['line'] = outcome['point']

        all_props.extend(player_props.values())

        # Rate limiting - be nice to the API
        time.sleep(0.5)

    return all_props


def create_comparison_df(props_list: List[Dict]) -> pd.DataFrame:
    """Create a DataFrame with all props organized for comparison"""
    if not props_list:
        return pd.DataFrame()

    df = pd.DataFrame(props_list)

    # Sort by game and player
    if not df.empty:
        df = df.sort_values(['game', 'player'])

    return df


def calculate_average_odds(row: pd.Series, bet_type: str) -> float:
    """Calculate average odds for a given bet type (over or under)"""
    odds_values = []

    # Collect all odds for this bet type from different bookmakers
    for bookmaker in BOOKMAKERS:
        col_name = f"{bookmaker}_{bet_type}"
        if col_name in row and pd.notna(row[col_name]):
            odds_values.append(row[col_name])

    if not odds_values:
        return None

    # Calculate simple average of American odds
    return round(sum(odds_values) / len(odds_values), 1)


def export_to_csv(all_data: List[Dict], filename: str = None):
    """Export all props data to CSV with averages and highlighting"""
    if not all_data:
        print("No data to export")
        return

    df = pd.DataFrame(all_data)

    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'nba_player_props_{timestamp}.csv'

    # Calculate average odds for over and under
    df['avg_over'] = df.apply(lambda row: calculate_average_odds(row, 'over'), axis=1)
    df['avg_under'] = df.apply(lambda row: calculate_average_odds(row, 'under'), axis=1)

    # Flag high probability bets (average odds less than -140)
    # Less than -140 means more negative, e.g., -160, -190
    df['HIGH_PROB'] = df.apply(
        lambda row: 'YES' if (
            (pd.notna(row['avg_over']) and row['avg_over'] < -140) or
            (pd.notna(row['avg_under']) and row['avg_under'] < -140)
        ) else '',
        axis=1
    )

    # Reorder columns for better readability
    base_cols = ['HIGH_PROB', 'game', 'game_time', 'player', 'market', 'line', 'avg_over', 'avg_under']
    bookmaker_cols = sorted([col for col in df.columns if any(book in col for book in BOOKMAKERS)])
    df = df[base_cols + bookmaker_cols]

    df.to_csv(filename, index=False)

    # Statistics
    high_prob_count = len(df[df['HIGH_PROB'] == 'YES'])

    print(f"\n✓ Data exported to {filename}")
    print(f"✓ Total rows: {len(df)}")
    print(f"✓ Markets covered: {df['market'].nunique()}")
    print(f"✓ Players: {df['player'].nunique()}")
    print(f"✓ High probability bets (< -140): {high_prob_count}")


def main():
    """Main execution function"""
    print("=" * 60)
    print("NBA Player Props Odds Comparison Tool")
    print("=" * 60)

    if API_KEY == 'YOUR_API_KEY_HERE':
        print("\n⚠ WARNING: Please set your API key!")
        print("Get a free API key at: https://the-odds-api.com/")
        print("Set it as environment variable: export ODDS_API_KEY='your_key'")
        print("Or edit the script and replace YOUR_API_KEY_HERE\n")
        return

    # Fetch all NBA games
    games = fetch_nba_games()
    if not games:
        print("No upcoming games found")
        return

    print(f"\nFetching props for {len(PLAYER_PROP_MARKETS)} markets...")
    print(f"Target bookmakers: {', '.join(BOOKMAKERS)}\n")

    all_props_data = []

    # Fetch each market type
    for market in PLAYER_PROP_MARKETS:
        print(f"\n--- Processing {market} ---")
        market_props = parse_props_data(games, market)
        all_props_data.extend(market_props)
        print(f"Found {len(market_props)} props for {market}")

    # Export to CSV
    export_to_csv(all_props_data)

    print("\n" + "=" * 60)
    print("✓ Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
