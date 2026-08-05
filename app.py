from flask import Flask, render_template, request
import pandas as pd
import os
from customer_segmentation import process_customer_segmentation

app = Flask(__name__)

# Create output folder
os.makedirs("output", exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    # Check uploaded file
    if "file" not in request.files:
        return "No file uploaded."

    file = request.files["file"]

    if file.filename == "":
        return "Please select a CSV file."

    try:

        # Read Dataset
        df = pd.read_csv(file, encoding="ISO-8859-1")

        # Dataset Information
        original_rows = len(df)
        original_columns = len(df.columns)
        column_names = df.columns.tolist()

        missing_values = df.isnull().sum().sum()
        duplicate_rows = df.duplicated().sum()

        # Data Cleaning
        df = df.dropna()
        df = df.drop_duplicates()
        df = df[df["Quantity"] > 0]
        df = df[df["UnitPrice"] > 0]

        cleaned_rows = len(df)

        # Save Cleaned Data
        df.to_csv(
            "output/cleaned_data.csv",
            index=False
        )

        # Reset file pointer
        file.seek(0)

        # Perform Customer Segmentation
        rfm = process_customer_segmentation(file)
                # ===============================
        # Statistics
        # ===============================
        total_customers = len(rfm)

        avg_spending = round(
            rfm["Monetary"].mean(),
            2
        )

        highest_spending = round(
            rfm["Monetary"].max(),
            2
        )

        best_customer = rfm["Monetary"].idxmax()

        # ===============================
        # Segment Summary
        # ===============================
        segment_summary = (
            rfm["Segment"]
            .value_counts()
            .reset_index()
        )

        segment_summary.columns = [
            "Segment",
            "Customers"
        ]

        # ===============================
        # Save Output Files
        # ===============================
        rfm.to_csv(
            "output/rfm_table.csv"
        )

        # ===============================
        # Convert Tables to HTML
        # ===============================
        table = rfm.head(10).to_html(
            classes="table table-striped",
            border=0
        )

        segment_table = segment_summary.to_html(
            classes="table table-striped",
            border=0,
            index=False
        )

        # ===============================
        # Chart Data
        # ===============================
        chart_labels = segment_summary["Segment"].tolist()

        chart_values = segment_summary["Customers"].tolist()

        # ===============================
        # Render Result Page
        # ===============================
        return render_template(
            "result.html",
            filename=file.filename,
            rows=original_rows,
            columns=original_columns,
            column_names=column_names,
            cleaned_rows=cleaned_rows,
            total_customers=total_customers,
            avg_spending=avg_spending,
            highest_spending=highest_spending,
            best_customer=best_customer,
            table=table,
            segment_table=segment_table,
            labels=chart_labels,
            values=chart_values
        )

    except Exception as e:
        return render_template(
            "error.html",
            error=str(e)
        )


if __name__ == "__main__":
    app.run(debug=True)