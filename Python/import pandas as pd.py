import pandas as pd

BLANK_PKS = True

df = pd.read_csv("shakespeare_plays.csv").drop(columns="Unnamed: 0")

# Number lines
df.insert(0, "line_id", range(1, len(df) + 1))

# Genre table
genre = pd.DataFrame({"genre_name": sorted(df["genre"].unique())})
genre.insert(0, "genre_id", range(1, len(genre) + 1))

# Plays table
plays = (df[["play_name", "genre"]].drop_duplicates()
         .sort_values("play_name").reset_index(drop=True))
plays.insert(0, "play_id", range(1, len(plays) + 1))
plays = plays.merge(genre, left_on="genre", right_on="genre_name")
plays = plays.rename(columns={"play_name": "play_title"})
plays = plays[["play_id", "genre_id", "play_title"]].sort_values("play_id")

# Characters table
chars = (df[["play_name", "character", "sex"]].drop_duplicates()
         .sort_values(["play_name", "character"]).reset_index(drop=True))
chars.insert(0, "character_id", range(1, len(chars) + 1))
chars = chars.merge(plays.rename(columns={"play_title": "play_name"})[["play_id", "play_name"]],
                    on="play_name")
characters = (chars.rename(columns={"sex": "character_sex", "character": "character_name"})
              [["character_id", "play_id", "character_sex", "character_name"]]
              .sort_values("character_id"))

# Play_lines table
play_lines = (df.merge(plays.rename(columns={"play_title": "play_name"})[["play_id", "play_name"]], on="play_name")
                .merge(chars[["character_id", "play_name", "character"]], on=["play_name", "character"]))
play_lines = (play_lines[["line_id", "character_id", "play_id", "act", "scene", "sentence", "text"]]
              .sort_values("line_id"))

tables = {"genre": (genre, "genre_id"), "plays": (plays, "play_id"),
          "characters": (characters, "character_id"), "play_lines": (play_lines, "line_id")}
for name, (t, pk) in tables.items():
    t = t.copy()
    if BLANK_PKS:
        t[pk] = ""
    t.to_csv(f"{name}.csv", index=False)