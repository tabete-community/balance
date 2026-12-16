# reads SEB data from a CSV file and produces a number of plots using pandas and plotly

import os

import pandas as pd
from plotly.graph_objects import Figure

pd.options.plotting.backend = "plotly"


# pd.options.plotting.backend = "plotly"

SEB_DATA_FILE = os.getenv("SEB_DATA_FILE")
if SEB_DATA_FILE is None:
    raise ValueError("SEB_DATA_FILE environment variable is not set")

def load_data() -> pd.DataFrame:
    """Load the SEB data from the CSV file."""
    df = pd.read_csv(SEB_DATA_FILE)
    df["Bokförd"] = pd.to_datetime(df["Bokförd"], format="%Y-%m-%d")
    df["Valutadatum"] = pd.to_datetime(df["Valutadatum"], format="%Y-%m-%d")
    return df

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Preprocess the SEB data."""
    df["Text"] = df["Text"].str.replace(r"/.*", "", regex=True).str.strip()
    # SEB costs
    df.loc[df["Typ"] == "Annan", "Text"] = "SEB"
    # collecting utlägg
    df.loc[
        (df["Typ"] == "Överföring") & (df["Text"] != "BOLAGSVERKET"), "Text"
    ] = "Utlägg"
    # utlägg payed by the card
    utlägg = [
        "LOKCHAN",
        "PAYPAL  MIND",
        "ZETTLE  MIND",
        "IKEA",
        "COOP HJARUP",
        "WILLYS LUND",
        "STORA COOP L",
        "STORA COOP B",
        "ICA KVANTUM",
        "HEMMAKVÄLL S",
        "BRODER JAKOB",
        "BILTEMA SWED",
        "KJELL & CO 0",
    ]
    df.loc[
        (df["Typ"] == "Kortköp") & (df["Text"].isin(utlägg)), "Text"
    ] = "Utlägg"

    df.loc[df["Text"] == "RÄTT   ENKELT MED EKONOM", "Text"] = (
        "RÄTT & ENKELT MED EKONOM"
    )
    return df

def balance_figure(df: pd.DataFrame) -> Figure:
    """Create a balance figure from the SEB data."""
    fig = df.plot(
        kind="scatter",
        x="Bokförd",
        y="Bokfört saldo",
        title="Bokfört saldo över tid",
        subtitle=f"{min(df['Bokförd'])} - {max(df['Bokförd'])}",
        color="Text",
    )
    daily_balance = (
        df.sort_values("Bokförd")
        .set_index("Bokförd")["Bokfört saldo"]
        .resample("D")
        .last()
        .ffill()
    )
    balance_30d = daily_balance.rolling("30D", min_periods=1).mean()
    fig.add_scatter(
        x=balance_30d.index,
        y=balance_30d,
        mode="lines",
        name="30-dagars glidande medelvärde",
        line={"color": "black", "width": 1},
    )
    balance_90d = daily_balance.rolling("90D", min_periods=1).mean()
    fig.add_scatter(
        x=balance_90d.index,
        y=balance_90d,
        mode="lines",
        name="90-dagars glidande medelvärde",
        line={"color": "red", "width": 1},
    )
    fig.update_traces(
        marker={"size": 10},
        selector={"type": "scatter", "mode": "markers"},
    )
    return fig

def transactions_figure(df: pd.DataFrame) -> Figure:
    """Create a transactions figure from the SEB data."""
    fig = df.plot(
        kind="scatter",
        x="Bokförd",
        y="Insättningar/uttag",
        title="Transaktioner över tid",
        subtitle=f"{min(df['Bokförd'])} - {max(df['Bokförd'])}",
        color="Text",
    )
    fig.update_traces(
        marker={"size": 10},
        selector={"type": "scatter", "mode": "markers"},
    )
    monthly_transactions = (
        df.set_index("Bokförd")["Insättningar/uttag"].resample("MS").sum()
    )

    fig.add_bar(
        x=monthly_transactions.index,
        y=monthly_transactions,
        name="Månadssumma",
        marker={"color": "grey", "opacity": 0.35},
        xperiod="M1",
        xperiodalignment="middle",
    )
    monthly_average = monthly_transactions.rolling(
        window=3,
        min_periods=1,
    ).mean()

    fig.add_scatter(
        x=monthly_average.index,
        y=monthly_average,
        mode="lines+markers",
        name="3 månaders rullande medel",
        line={"color": "grey", "width": 3},
        xperiod="M1",
        xperiodalignment="middle",
    )
    fig.update_layout(bargap=0.03)
    return fig

def expense_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with the expenses from the SEB data."""
    expenses = df[df["Insättningar/uttag"] < 0].copy()
    expenses["Insättningar/uttag"] = expenses["Insättningar/uttag"].abs()
    expenses = expenses.sort_values("Bokförd")
    # drop rows due to invoicing via tabete
    invoicers = [
        "FORTNOX FINANS AB",
        "PALUN AB",
        "ONE STEP UP AB",
    ]
    indices_to_drop = expenses[expenses["Text"].isin(invoicers)].index
    expenses.drop(indices_to_drop, inplace=True)
    print(expenses.head(10))
    return expenses

def expense_figure(df: pd.DataFrame) -> Figure:
    """Create an expense figure from the SEB data."""
    fig = df.plot(
        kind="scatter",
        x="Bokförd",
        y="Insättningar/uttag",
        title="Utgifter över tid",
        subtitle=f"{min(df['Bokförd'])} - {max(df['Bokförd'])}",
        color="Text",
    )
    fig.update_traces(
        marker={"size": 10},
        selector={"type": "scatter", "mode": "markers"},
    )
    monthly_expenses = (
        df.set_index("Bokförd")["Insättningar/uttag"].resample("MS").sum()
    )

    fig.add_bar(
        x=monthly_expenses.index,
        y=monthly_expenses,
        name="Månadssumma",
        marker={"color": "grey", "opacity": 0.35},
        xperiod="M1",
        xperiodalignment="middle",
    )
    monthly_average = monthly_expenses.rolling(
        window=3,
        min_periods=1,
    ).mean()

    fig.add_scatter(
        x=monthly_average.index,
        y=monthly_average,
        mode="lines+markers",
        name="3 månaders rullande medel",
        line={"color": "grey", "width": 3},
        xperiod="M1",
        xperiodalignment="middle",
    )
    fig.update_layout(bargap=0.03)
    return fig


def main() -> None:
    print("Hello from data")
    data = load_data()
    data = preprocess_data(data)
    print(data.head())
    balance_figure(data).show()
    transactions_figure(data).show()
    expenses = expense_data(data)
    expense_figure(expenses).show()
if __name__ == "__main__":
    main()
