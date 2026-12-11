
import json
import math
from unittest.mock import patch

from app import app
from stock_config import STOCKS


passed = 0
failed = 0
results = []


def check(name, condition):

    global passed, failed

    if condition:

        passed += 1
        status = "PASS"

    else:

        failed += 1
        status = "FAIL"

    results.append({
        "test": name,
        "status": status
    })

    print(f"[{status}] {name}")


def test_stock(client, ticker):

    print("\n" + "=" * 55)
    print("TESTING:", ticker)
    print("=" * 55)

    history = client.get(
        "/api/historical",
        query_string={"ticker": ticker}
    )

    history_data = history.get_json() or {}

    check(
        f"{ticker} historical API",
        history.status_code == 200
        and history_data.get("success") is True
        and len(history_data.get("prices", [])) > 100
    )

    metrics = client.get(
        "/api/metrics",
        query_string={"ticker": ticker}
    )

    metrics_data = metrics.get_json() or {}

    check(
        f"{ticker} evaluation metrics",
        metrics.status_code == 200
        and all(
            key in metrics_data
            for key in [
                "mae",
                "rmse",
                "mape",
                "r2",
                "directional_accuracy"
            ]
        )
    )

    predictions = client.get(
        "/api/predictions",
        query_string={"ticker": ticker}
    )

    prediction_data = predictions.get_json() or {}

    check(
        f"{ticker} test predictions",
        predictions.status_code == 200
        and prediction_data.get("success") is True
        and len(prediction_data.get("actual", [])) > 0
        and len(prediction_data.get("actual", []))
        == len(prediction_data.get("predicted", []))
    )

    response = client.get(
        "/api/predict",
        query_string={
            "ticker": ticker,
            "mode": "historical"
        }
    )

    data = response.get_json() or {}

    prediction_valid = (
        response.status_code == 200
        and data.get("success") is True
        and isinstance(
            data.get("predicted_price"),
            (int, float)
        )
        and math.isfinite(data["predicted_price"])
        and data["predicted_price"] > 0
    )

    check(
        f"{ticker} historical forecasting",
        prediction_valid
    )

    if prediction_valid:

        print(
            "Reference price:",
            data["last_price"],
            data["currency"]
        )

        print(
            "Predicted price:",
            data["predicted_price"],
            data["currency"]
        )

        print(
            "Prediction date:",
            data["prediction_date"]
        )

        print(
            "Predicted change:",
            data["predicted_change"],
            "%"
        )

        check(
            f"{ticker} correct currency",
            data["currency"] == STOCKS[ticker]["currency"]
        )

        check(
            f"{ticker} model input configuration",
            data.get("records_used") == 60
            and data.get("feature_count") == 12
        )

        check(
            f"{ticker} forecast date validation",
            data["prediction_date"] > data["last_date"]
        )

    else:

        check(f"{ticker} correct currency", False)

        check(
            f"{ticker} model input configuration",
            False
        )

        check(
            f"{ticker} forecast date validation",
            False
        )

        print("Prediction error:", data.get("error"))

    for chart in [
        "training_loss.png",
        "actual_vs_predicted.png",
        "prediction_error.png",
        "model_comparison.png"
    ]:

        chart_response = client.get(
            f"/api/chart/{ticker}/{chart}"
        )

        check(
            f"{ticker} {chart}",
            chart_response.status_code == 200
            and chart_response.mimetype == "image/png"
            and len(chart_response.data) > 0
        )

        chart_response.close()

    report = client.get(
        f"/api/download/{ticker}"
    )

    check(
        f"{ticker} downloadable CSV report",
        report.status_code == 200
        and report.mimetype == "text/csv"
        and "attachment" in report.headers.get(
            "Content-Disposition", ""
        )
        and len(report.data) > 0
    )

    report.close()


def run_tests():

    print("\n" + "=" * 55)
    print("STOCKVISION AI - AUTOMATED APPLICATION TESTING")
    print("=" * 55)

    with app.test_client() as client:

        dashboard = client.get("/")

        check(
            "Dashboard route",
            dashboard.status_code == 200
        )

        stocks_response = client.get("/api/stocks")

        stocks_data = stocks_response.get_json() or {}

        check(
            "All ten supported stocks",
            stocks_response.status_code == 200
            and len(stocks_data) == 10
        )

        for ticker in STOCKS:

            try:

                test_stock(client, ticker)

            except Exception as error:

                check(
                    f"{ticker} unexpected test error",
                    False
                )

                print("Error:", error)

        summary = client.get("/api/summary")

        summary_data = summary.get_json() or []

        check(
            "All models summary API",
            summary.status_code == 200
            and isinstance(summary_data, list)
            and len(summary_data) == 10
        )

        summary_report = client.get(
            "/api/download-summary"
        )

        check(
            "Combined summary CSV download",
            summary_report.status_code == 200
            and summary_report.mimetype == "text/csv"
            and "attachment" in summary_report.headers.get(
                "Content-Disposition", ""
            )
            and len(summary_report.data) > 0
        )

        summary_report.close()

        invalid = client.get(
            "/api/historical",
            query_string={"ticker": "INVALID"}
        )

        check(
            "Invalid ticker rejection",
            invalid.status_code == 400
        )

        # Simulate an unavailable internet connection.
        # No actual network request is performed here.

        with patch(
            "app.get_latest_stock_data",
            side_effect=ConnectionError(
                "Simulated internet failure"
            )
        ):

            fallback = client.get(
                "/api/predict",
                query_string={
                    "ticker": "AAPL",
                    "mode": "latest"
                }
            )

            fallback_data = fallback.get_json() or {}

            check(
                "Automatic historical data fallback",
                fallback.status_code == 200
                and fallback_data.get("success") is True
                and fallback_data.get("latest_data") is False
                and bool(fallback_data.get("warning"))
            )

    total = passed + failed

    print("\n" + "=" * 55)
    print("FINAL APPLICATION TEST RESULTS")
    print("=" * 55)

    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", failed)

    if total:

        print(
            "Pass percentage:",
            f"{passed / total * 100:.2f}%"
        )

    with open(
        "application_test_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {
                "total": total,
                "passed": passed,
                "failed": failed,
                "results": results
            },
            file,
            indent=4
        )

    print(
        "\nTest report saved:",
        "application_test_results.json"
    )

    if failed == 0:

        print("\nALL APPLICATION TESTS PASSED!")

    else:

        print("\nSOME TESTS REQUIRE ATTENTION.")

    raise SystemExit(0 if failed == 0 else 1)


if __name__ == "__main__":

    run_tests()
