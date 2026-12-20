from pathlib import Path
import pm4py
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "BPI_Challenge_2013_incidents.xes"


def load_dataset():

    log = pm4py.read_xes(str(DATA_PATH))

    df = pm4py.convert_to_dataframe(log)

    return df




if __name__ == "__main__":

    df = load_dataset()

    print("\nTOTAL EVENTS")
    print(len(df))

    print("\nUNIQUE INCIDENTS")
    print(df["case:concept:name"].nunique())

    print("\nIMPACT DISTRIBUTION")
    print(df["impact"].value_counts())

    print("\nACTIVITY DISTRIBUTION")
    print(df["concept:name"].value_counts())

    print("\nLIFECYCLE TRANSITIONS")
    print(df["lifecycle:transition"].value_counts())

    print("\nTOP 10 ORGANIZATIONAL GROUPS")
    print(df["org:group"].value_counts().head(10))

    print("\nDATASET TIME RANGE")
    print("Start:", df["time:timestamp"].min())
    print("End:", df["time:timestamp"].max())

    print("\nEVENTS PER INCIDENT")

    events_per_incident = df.groupby(
        "case:concept:name"
    ).size()

    print(events_per_incident.describe())

    print("\nINCIDENTS WITH CHANGING IMPACT")

    impact_counts = df.groupby(
        "case:concept:name"
    )["impact"].nunique()

    print((impact_counts > 1).sum())