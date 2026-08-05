import pandas as pd


def process_customer_segmentation(file):

    # Read Dataset
    df = pd.read_csv(file, encoding="ISO-8859-1")

    # Remove Missing Values
    df = df.dropna()

    # Remove Duplicates
    df = df.drop_duplicates()

    # Remove Invalid Quantity
    df = df[df["Quantity"] > 0]

    # Remove Invalid Unit Price
    df = df[df["UnitPrice"] > 0]

    # Convert Invoice Date
    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    df = df.dropna(subset=["InvoiceDate"])

    # Total Amount
    df["TotalAmount"] = (
        df["Quantity"] *
        df["UnitPrice"]
    )

    # Reference Date
    reference_date = (
        df["InvoiceDate"].max()
        + pd.Timedelta(days=1)
    )

    # RFM Table
    rfm = df.groupby("CustomerID").agg({

        "InvoiceDate": lambda x: (
            reference_date - x.max()
        ).days,

        "InvoiceNo": "nunique",

        "TotalAmount": "sum"

    })

    rfm.columns = [
        "Recency",
        "Frequency",
        "Monetary"
    ]

    # R Score
    rfm["R_Score"] = pd.qcut(
        rfm["Recency"],
        5,
        labels=[5, 4, 3, 2, 1],
        duplicates="drop"
    )

    # F Score
    rfm["F_Score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"),
        5,
        labels=[1, 2, 3, 4, 5],
        duplicates="drop"
    )

    # M Score
    rfm["M_Score"] = pd.qcut(
        rfm["Monetary"],
        5,
        labels=[1, 2, 3, 4, 5],
        duplicates="drop"
    )

    # RFM Score
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str)
        + rfm["F_Score"].astype(str)
        + rfm["M_Score"].astype(str)
    )

    # Customer Segmentation
    def segment_customer(score):

        score = int(score)

        if score >= 555:
            return "Champion"

        elif score >= 455:
            return "Loyal Customer"

        elif score >= 355:
            return "Potential Loyalist"

        elif score >= 255:
            return "Needs Attention"

        else:
            return "At Risk"

    rfm["Segment"] = (
        rfm["RFM_Score"]
        .astype(int)
        .apply(segment_customer)
    )

    return rfm