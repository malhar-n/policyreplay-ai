import pandas as pd
from pathlib import Path
from data_loader import load_dataset
from preprocessing import preprocess_data

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" / "incidents.csv"
)

def calculate_waiting_time(events):

    waiting_start = None

    waiting_durations = []

    for _, event in events.iterrows():

        status = event["status"]

        timestamp = event["timestamp"]

        if status == "Awaiting Assignment":

            if waiting_start is None:

                waiting_start = timestamp

        elif waiting_start is not None:

            duration = (
                timestamp - waiting_start
            ).total_seconds() / 60

            waiting_durations.append(duration)

            waiting_start = None

    incomplete_wait = waiting_start is not None

    return {
        "assignment_wait_time": (
            max(waiting_durations)
            if waiting_durations else None
        ),
        "total_assignment_wait_time": sum(waiting_durations),
        "waiting_interval_count": len(waiting_durations),
        "incomplete_wait": incomplete_wait
    }

def extract_incident_features(df):

    records = []

    for incident_id, events in df.groupby("incident_id"):

        first_event = events["timestamp"].iloc[0]

        last_event = events["timestamp"].iloc[-1]

        impact = events["impact"].iloc[0]

        event_count = len(events)

        resolved_events = events[
            events["status"] == "Resolved"
        ]

        if not resolved_events.empty:

            resolution_timestamp = (
                resolved_events["timestamp"].iloc[0]
            )

            resolution_time = (
                resolution_timestamp - first_event
            ).total_seconds() / 60

            is_resolved = True

        else:

            resolution_time = None
            is_resolved = False

        groups = events["group"].tolist()

        group_change_count = 0

        for i in range(1, len(groups)):

            if groups[i] != groups[i - 1]:

                group_change_count += 1
        waiting_features = calculate_waiting_time(events)
        record = {
            "incident_id": incident_id,
            "impact": impact,
            "first_event_time": first_event,
            "last_event_time": last_event,
            "event_count": event_count,
            "resolution_time": resolution_time,
            "is_resolved": is_resolved,
            "group_change_count": group_change_count
        }

        record.update(waiting_features)
        records.append(record)

    return pd.DataFrame(records)


if __name__ == "__main__":

    raw_df = load_dataset()

    clean_df = preprocess_data(raw_df)

    incident_df = extract_incident_features(clean_df)

    print("\nINCIDENT LEVEL DATASET")
    print(incident_df.head(10).to_string())

    print("\nDATASET SHAPE")
    print(incident_df.shape)

    print("\nINCIDENT LEVEL IMPACT DISTRIBUTION")
    print(incident_df["impact"].value_counts())

    print("\nRESOLUTION STATUS")
    print(incident_df["is_resolved"].value_counts())

    print("\nRESOLUTION TIME STATISTICS")
    print(incident_df["resolution_time"].describe())

    print("\nGROUP CHANGE STATISTICS")
    print(incident_df["group_change_count"].describe())

    print("\nASSIGNMENT WAITING STATISTICS")
    print(incident_df["assignment_wait_time"].describe())

    print("\nINCOMPLETE WAITING INTERVALS")
    print(incident_df["incomplete_wait"].value_counts())

    print("\nMISSING FEATURE VALUES")
    print(incident_df.isnull().sum())

    OUTPUT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    incident_df.to_csv(OUTPUT_PATH, index=False)

    print("\nDATASET EXPORTED SUCCESSFULLY")
    print(OUTPUT_PATH)