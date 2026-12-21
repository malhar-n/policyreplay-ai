import pandas as pd
from data_loader import load_dataset


def preprocess_data(df):

    df = df.copy()

    df = df.rename(columns={
        "case:concept:name": "incident_id",
        "concept:name": "activity",
        "time:timestamp": "timestamp",
        "lifecycle:transition": "status",
        "org:group": "group",
        "org:resource": "resource"
    })

    df["impact"] = df["impact"].str.lower()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True
    )

    df = df.sort_values(
        by=["incident_id", "timestamp"],
        kind="stable"
    )

    df = df.reset_index(drop=True)

    return df


if __name__ == "__main__":

    df = load_dataset()

    clean_df = preprocess_data(df)

    print("\nCLEANED DATASET")
    print(clean_df.head(10).to_string())

    print("\nDATASET SHAPE")
    print(clean_df.shape)

    print("\nIMPACT CATEGORIES")
    print(clean_df["impact"].unique())

    print("\nEXACT DUPLICATE ROWS")
    print(clean_df.duplicated().sum())