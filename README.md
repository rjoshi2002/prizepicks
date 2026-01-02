# NBA Player Props Odds Comparison Tool

This tool fetches basketball player prop odds from multiple sportsbooks and exports them to CSV for analysis in Google Sheets.

## Sportsbooks Tracked
- FanDuel
- DraftKings
- Caesars (William Hill US)
- BetMGM
- Pinnacle

## Player Prop Markets
- Points
- Rebounds
- Assists
- Three-Pointers Made
- Blocks
- Steals
- Turnovers
- Points + Rebounds + Assists
- Points + Rebounds
- Points + Assists
- Rebounds + Assists

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get API Key
1. Go to [The Odds API](https://the-odds-api.com/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Free tier includes 500 requests/month

### 3. Set API Key
**Option A: Environment Variable (Recommended)**
```bash
export ODDS_API_KEY='your_api_key_here'
```

**Option B: Edit the Script**
Open `fetch_odds.py` and replace `YOUR_API_KEY_HERE` with your actual API key on line 15.

## Usage

Run the script:
```bash
python fetch_odds.py
```

The script will:
1. Fetch all upcoming NBA games
2. Pull player props from all tracked sportsbooks
3. Export to CSV file: `nba_player_props_YYYYMMDD_HHMMSS.csv`

## CSV Output Format

The CSV includes columns:
- `HIGH_PROB`: Marked "YES" for bets with average odds < -140 (high probability)
- `game`: Matchup (e.g., "Lakers @ Warriors")
- `game_time`: When the game starts
- `player`: Player name
- `market`: Type of prop bet (e.g., "player_points")
- `line`: The prop line (e.g., 25.5 points)
- `avg_over`: Average odds across all sportsbooks for Over
- `avg_under`: Average odds across all sportsbooks for Under
- `fanduel_over`: FanDuel odds for Over
- `fanduel_under`: FanDuel odds for Under
- `draftkings_over`: DraftKings odds for Over
- ... (and so on for each sportsbook)

### Understanding the Averages
- Average odds are calculated by taking the mean of all available sportsbook odds
- Works with both positive and negative American odds
- Helps quickly identify consensus pricing across books

### High Probability Indicator
- Rows marked "YES" in `HIGH_PROB` have average odds less than -140
- Examples: -160, -190, -250 would be flagged
- These represent bets that sportsbooks heavily favor to hit
- Useful for parlay building or finding sharp money

## Finding Value Bets

Once you have the CSV:
1. **Open in Google Sheets**
2. **Filter for HIGH_PROB = "YES"** to see the most likely bets to hit
3. **Compare odds across sportsbooks** for the same prop
4. **Look for discrepancies** where one book offers significantly better odds than the average
5. **Calculate implied probability**:
   - -110 = 52.4%
   - +100 = 50%
   - +110 = 47.6%
   - Formula: Negative odds = |odds| / (|odds| + 100) × 100
   - Formula: Positive odds = 100 / (odds + 100) × 100
6. **Find arbitrage opportunities** where you can bet both sides profitably

### Google Sheets Conditional Formatting (Optional)
To visually highlight high probability bets:
1. Select the entire data range
2. Go to Format → Conditional formatting
3. Format rules → "Custom formula is"
4. Enter: `=$A2="YES"` (assuming HIGH_PROB is column A)
5. Choose a fill color (e.g., light green or yellow)
6. Click "Done"

This will automatically color all high-probability bets for easy scanning.

## Notes
- API rate limits: 500 requests/month on free tier
- Each run uses approximately 10-30 requests depending on games and markets
- Data refreshes in real-time - odds change frequently
- Always verify odds on the actual sportsbook before placing bets
