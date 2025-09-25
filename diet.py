import os
import pandas as pd
from logger import logger

# Build absolute path to dataset/diet.csv (always works regardless of where app.py is run)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root
DATA_PATH = "dataset/diet.csv"


print("Loading diet.csv from:", DATA_PATH)  # debug
df = pd.read_csv(DATA_PATH)


def recommend_Diet(prakriti: str) -> list[str]:
    try:
        recommends = (
            df.loc[df["Doshas"] == prakriti]
            .drop("Doshas", axis=1)
            .to_numpy()
            .tolist()[0]
        )
        recommends[0] = f"<b>To Consume : </b>{recommends[0]}"
        recommends[1] = f"<b>To Avoid : </b>{recommends[1]}"
        return recommends
    except IndexError as ie:
        logger.error(f"Rather than Prakrit given {ie}")
        return [f"No diet recommendation found for {prakriti}."]
