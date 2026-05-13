### Large - Scale
import pandas as pd


# 1. Read the data from folder
def read_csv(filename, mac):
    df = pd.read_csv(filename)

    reference_df = df[df['mac'] == mac].copy()
    return df


