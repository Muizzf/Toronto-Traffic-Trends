from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DATA_PATH = DATA_DIR / "Traffic_Collisions_Toronto_data.csv"

df = pd.read_csv(DATA_PATH, low_memory=False)

#clean
df = df.replace("NSA", pd.NA)

# turn live data stored as text --> numbers 
df["Hour"] = pd.to_numeric(df["Hour"], errors="coerce")
df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
df["Fatalities"] = pd.to_numeric(df["Fatalities"], errors="coerce")
df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce").fillna(0)
df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce").fillna(0)

df = df.dropna(subset=["Hour", "Year"])

bool_cols = ["Injury_Collisions", "FTR_Collisions", "PD_Collisions"]
for col in bool_cols:
    df[col] = df[col].map({"YES": 1, "NO": 0}).fillna(0).astype(int)

df["OccurrenceDate"] = pd.to_datetime(df["OccurrenceDate"], errors="coerce")

# remove rows with no date (not useful for analysis)
df = df.dropna(subset=["OccurrenceDate"])

df["Hour"] = df["Hour"].astype(int)
df["Year"] = df["Year"].astype(int)
df["Fatalities"] = df["Fatalities"].fillna(0).astype(int)

#create new severity column with weighted scores
df["severity_score"] = (
    df["Fatalities"] * 3 +
    df["Injury_Collisions"] * 2 +
    df["FTR_Collisions"] * 1
)

# new date column
df["Date"] = df["OccurrenceDate"].dt.date

# dataframe without location data for the locaiton analysis
df_loc = df[(df["Longitude"] != 0) & (df["Latitude"] != 0)]

#df.to_csv("data/cleaned.csv", index=False)


DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

MONTH_ORDER = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December"
]

RUSH_HOURS = list(range(7, 10)) + list(range(16, 19))

TOTAL_DAYS = df["Date"].nunique()


#.size() - counts rows icluding empty ones
# value_counts() - couints unique values in a column, excluding empty ones


def pct(part, whole, digits=2):
    return round(float(part) / float(whole) * 100, digits) if whole else 0


#overview kpis
def total_accidents():
    return len(df)

def total_fatalities():
    return int(df["Fatalities"].sum())

def total_injury_rate():
    return float(df["Injury_Collisions"].sum() / len(df))

def avg_daily_accidents():
    return float(df.groupby("Date").size().mean())

#overview charts
def accidents_by_year():
    result = df.groupby("Year").size()
    return result.to_dict()

def fatalities_by_year():
    result = df.groupby("Year")["Fatalities"].sum()
    return result.to_dict()


# time analysis kpis

def peak_hour():
    return int(df.groupby("Hour").size().idxmax())

def most_dangerous_day():
    result = df.groupby("Day_of_Week").size()
    return result.idxmax()

# avg by each continuous month
def avg_by_month():
    counts = df.groupby("Month").size()
    times_seen = df.groupby("Month")["Year"].nunique()
    return (counts / times_seen).reindex(MONTH_ORDER, fill_value=0)

def most_dangerous_month():
    return avg_by_month().idxmax()

def compute_rush_hour_share():
    rush_df = df[df["Hour"].isin(RUSH_HOURS)]

    total = len(df)
    rush_count = len(rush_df)

    return {
        "rush_hour_accidents": rush_count,
        "total_accidents": total,
        "rush_hour_share": round((rush_count / total) * 100, 2) if total else 0
    }

def time_summary():
    # numbers for the notes on the time analysis page

    by_hour = df.groupby("Hour").size()
    by_day = df["Day_of_Week"].value_counts().reindex(DAY_ORDER, fill_value=0)
    by_month = avg_by_month()

    is_weekend = df["Day_of_Week"].isin(["Saturday", "Sunday"]) 
    weekend_days = df.loc[is_weekend, "Date"].nunique()
    weekday_days = df.loc[~is_weekend, "Date"].nunique()

    peak = int(by_hour.idxmax())

    # the busiest three hours in a row, .rolling() sums the current and prev 2 rows, .shift() moves result back up 2 rows so that the sum is aligned with the first hour in the window
    three_hours = by_hour.reindex(range(24), fill_value=0).rolling(3).sum().shift(-2)
    window_start = int(three_hours.idxmax())

    return {
        "peak_hour": peak,
        "peak_hour_share": pct(by_hour.max(), len(df), 1),
        "quietest_hour": int(by_hour.idxmin()),
        "window_start": window_start,
        "window_share": pct(three_hours.max(), len(df), 1),
        "busiest_day": by_day.idxmax(),
        "quietest_day": by_day.idxmin(),
        "busiest_vs_quietest_day_pct": pct(by_day.max() - by_day.min(), by_day.min(), 0),
        "weekday_avg": round(float((~is_weekend).sum() / weekday_days), 1),
        "weekend_avg": round(float(is_weekend.sum() / weekend_days), 1),
        "busiest_month": by_month.idxmax(),
        "quietest_month": by_month.idxmin(),
        "busiest_month_avg": round(float(by_month.max())),
        "quietest_month_avg": round(float(by_month.min())),
    }

# time analysis Charts
def accidents_by_hour():
    result = df.groupby("Hour").size()
    return result.to_dict()

def accidents_by_day():
    result = (
        df["Day_of_Week"]
        .value_counts()
        .reindex(DAY_ORDER, fill_value=0)
    )

    return {
        "labels": DAY_ORDER,
        "values": result.tolist()
    }

def accidents_by_month():
    result = avg_by_month().round(0).astype(int)

    return {
            "labels": MONTH_ORDER,
            "values": result.tolist()
        }

# accidents per month across all years
def accidents_by_month_year():
    result = df.groupby(["Year", df["OccurrenceDate"].dt.month]).size()

    return {
        "labels": [f"{MONTH_ORDER[month - 1][:3]} {year}" for year, month in result.index],
        "values": result.tolist()
    }

# avg collisions/hour on a weekday vs weekend day
def hourly_by_day_type():
    is_weekend = df["Day_of_Week"].isin(["Saturday", "Sunday"])
    hours = list(range(24))

    weekday = df[~is_weekend].groupby("Hour").size().reindex(hours, fill_value=0)
    weekend = df[is_weekend].groupby("Hour").size().reindex(hours, fill_value=0)

    weekday_days = df.loc[~is_weekend, "Date"].nunique()
    weekend_days = df.loc[is_weekend, "Date"].nunique()

    return {
        "labels": hours,
        "weekday": (weekday / weekday_days).round(2).tolist(),
        "weekend": (weekend / weekend_days).round(2).tolist()
    }

def rush_vs_non_rush():
    rush_count = int(df["Hour"].isin(RUSH_HOURS).sum())
    other_count = len(df) - rush_count

    rush_hours = len(RUSH_HOURS)
    other_hours = 24 - rush_hours

    return { 
        "labels": ["Rush Hours", "All Other Hours"],
        "values": [
            round(rush_count / rush_hours / TOTAL_DAYS, 2), #avg accident /hr/day
            round(other_count / other_hours / TOTAL_DAYS, 2)
        ]
    }


#severity kpis

def total_injury_collisions():
    return int(df["Injury_Collisions"].sum())