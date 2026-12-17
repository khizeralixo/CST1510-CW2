# I created a Game class to represent one video game record cleanly

class Game:
    def __init__(self, name, platform, year, genre, publisher, global_sales):
        self.name = name.strip()
        self.platform = platform.strip()
        self.year = int(year)
        self.genre = genre.strip()
        self.publisher = publisher.strip()
        self.global_sales = float(global_sales)

# I check if the game sold at least 1 million copies worldwide

    def is_hit(self):
        return self.global_sales >= 1.0

# I convert the object into a dictionary so add_record can save it to SQLite

    def to_dict(self):
        return {
            "Rank": 0,
            "Name": self.name,
            "Platform": self.platform,
            "Year": self.year,
            "Genre": self.genre,
            "Publisher": self.publisher,
            "NA_Sales": 0.0,
            "EU_Sales": 0.0,
            "JP_Sales": 0.0,
            "Other_Sales": 0.0,
            "Global_Sales": self.global_sales,
    }

# I created a GameStats helper class to summarize filtered game data for the dashboard

class GameStats:
    def __init__(self, df):
        self.df = df

    def total_games(self):
        return len(self.df)

    def average_sales(self):
        if self.df.empty:
            return 0.0
        return round(self.df["Global_Sales"].mean(), 2)

    def top_game_name(self):
        if self.df.empty:
            return "N/A"
        top_row = self.df.sort_values("Global_Sales", ascending = False).iloc[0]
        return top_row["Name"]

    # I count how many games sold at least 1 million copies worldwide.

    def hit_count(self):
        return int((self.df["Global_Sales"] >= 1.0).sum())