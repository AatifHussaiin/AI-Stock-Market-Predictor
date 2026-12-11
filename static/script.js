
"use strict";

const $ = id => document.getElementById(id);

let stocks = {};
let historicalData = null;
let currentTicker = "AAPL";
let requestVersion = 0;

const chartConfig = {
    responsive: true,
    displaylogo: false
};


// ==========================================
// 1. HELPER FUNCTIONS
// ==========================================

async function fetchJSON(url) {

    const response = await fetch(url);

    const data = await response.json();

    if (!response.ok || data.success === false) {

        throw new Error(
            data.error || "Request failed."
        );

    }

    return data;

}


function money(value, digits = 2) {

    const currency =
        stocks[currentTicker]?.currency || "USD";

    return new Intl.NumberFormat(

        currency === "INR" ? "en-IN" : "en-US",

        {
            style: "currency",
            currency: currency,
            minimumFractionDigits: digits,
            maximumFractionDigits: digits
        }

    ).format(value);

}


function number(value, digits = 4) {

    return Number(value).toFixed(digits);

}


function setText(id, value) {

    $(id).textContent = value;

}


function showWarning(message) {

    const element = $("prediction-warning");

    element.textContent = message || "";

    element.hidden = !message;

}


function chartLayout(yTitle = "") {

    return {

        paper_bgcolor: "#111c2e",

        plot_bgcolor: "#111c2e",

        font: {
            color: "#94a3b8",
            family: "Segoe UI, Arial"
        },

        margin: {
            l: 70,
            r: 25,
            t: 25,
            b: 55
        },

        height: 380,

        xaxis: {

            gridcolor: "#233149",

            rangeslider: {
                visible: false
            }

        },

        yaxis: {

            title: yTitle,

            gridcolor: "#233149",

            autorange: true

        },

        legend: {

            orientation: "h",

            y: 1.12

        },

        hovermode: "closest"

    };

}


// ==========================================
// 2. HISTORICAL MARKET CHART
// ==========================================

function drawHistoricalChart() {

    if (!historicalData) return;

    const period = $("period").value;

    const type = $("chart-type").value;

    const start = period === "all"
        ? 0
        : Math.max(
            0,
            historicalData.dates.length - Number(period)
        );

    const dates = historicalData.dates.slice(start);

    const prices = historicalData.prices.slice(start);

    let trace;

    if (type === "candle") {

        trace = {

            type: "candlestick",

            x: dates,

            open: historicalData.open.slice(start),

            high: historicalData.high.slice(start),

            low: historicalData.low.slice(start),

            close: prices,

            increasing: {
                line: { color: "#34d399" }
            },

            decreasing: {
                line: { color: "#fb7185" }
            },

            name: currentTicker

        };

    } else {

        trace = {

            type: "scatter",

            mode: "lines",

            x: dates,

            y: prices,

            name: currentTicker,

            line: {
                color: "#38bdf8",
                width: 2.5
            },

            fill: "tozeroy",

            fillcolor: "rgba(56,189,248,0.07)"

        };

    }

    Plotly.react(

        "historical-chart",

        [trace],

        chartLayout(
            stocks[currentTicker].currency
        ),

        chartConfig

    );

}


// ==========================================
// 3. ACTUAL VS PREDICTED CHART
// ==========================================

function drawPredictionChart(data) {

    const traces = [

        {

            x: data.dates,

            y: data.actual,

            type: "scatter",

            mode: "lines",

            name: "Actual Price",

            line: {
                color: "#38bdf8",
                width: 2
            }

        },

        {

            x: data.dates,

            y: data.predicted,

            type: "scatter",

            mode: "lines",

            name: "Advanced LSTM",

            line: {
                color: "#f472b6",
                width: 2,
                dash: "dot"
            }

        },

        {

            x: data.dates,

            y: data.baseline,

            type: "scatter",

            mode: "lines",

            name: "Persistence Baseline",

            line: {
                color: "#94a3b8",
                width: 1.5
            },

            visible: "legendonly"

        }

    ];

    Plotly.react(

        "prediction-chart",

        traces,

        chartLayout(
            stocks[currentTicker].currency
        ),

        chartConfig

    );

}


// ==========================================
// 4. DISPLAY MODEL PERFORMANCE
// ==========================================

function displayMetrics(metrics) {

    setText("mae", money(metrics.mae));

    setText("rmse", money(metrics.rmse));

    setText("mape", number(metrics.mape, 2) + "%");

    setText("r2", number(metrics.r2));

    setText(

        "directional-accuracy",

        number(metrics.directional_accuracy, 2) + "%"

    );

    setText(

        "test-period",

        `${metrics.test_start_date} to ` +
        `${metrics.test_end_date} · ` +
        `${metrics.testing_records} test records`

    );

    const original = metrics.original_model;

    const rows = [

        [
            "MAE",
            money(metrics.mae, 4),
            money(metrics.baseline_mae, 4),
            original ? money(original.mae, 4) : "—"
        ],

        [
            "RMSE",
            money(metrics.rmse, 4),
            money(metrics.baseline_rmse, 4),
            original ? money(original.rmse, 4) : "—"
        ],

        [
            "MAPE",
            number(metrics.mape) + "%",
            number(metrics.baseline_mape) + "%",
            original ? number(original.mape) + "%" : "—"
        ],

        [
            "R²",
            number(metrics.r2),
            number(metrics.baseline_r2),
            original ? number(original.r2) : "—"
        ]

    ];

    const body = $("comparison-body");

    body.replaceChildren();

    rows.forEach(row => {

        const tr = document.createElement("tr");

        row.forEach(value => {

            const td = document.createElement("td");

            td.textContent = value;

            tr.appendChild(td);

        });

        body.appendChild(tr);

    });

    const improvement = (

        (metrics.baseline_mae - metrics.mae) /

        metrics.baseline_mae

    ) * 100;

    let message;

    if (metrics.beats_baseline) {

        message =

            `The advanced LSTM reduced MAE by ` +

            `${improvement.toFixed(2)}% compared ` +

            `with the persistence baseline.`;

    } else {

        message =

            "The persistence baseline achieved " +

            "lower or equal MAE. The LSTM does not " +

            "demonstrate superior MAE performance " +

            "on this test dataset.";

    }

    setText("baseline-message", message);

    const ticker = encodeURIComponent(currentTicker);

    $("training-image").src =

        `/api/chart/${ticker}/training_loss.png`;

    $("error-image").src =

        `/api/chart/${ticker}/prediction_error.png`;

    $("comparison-image").src =

        `/api/chart/${ticker}/model_comparison.png`;

    $("download-report").href =

        `/api/download/${ticker}`;

}


// ==========================================
// 5. GENERATE ADVANCED AI PREDICTION
// ==========================================

async function predictStock() {

    const version = ++requestVersion;

    const ticker = currentTicker;

    const mode = $("prediction-mode").value;

    const button = $("predict-button");

    button.disabled = true;

    button.textContent = "Generating prediction...";

    $("stock-select").disabled = true;

    $("prediction-mode").disabled = true;

    showWarning("");

    setText("forecast-price", "—");

    setText("forecast-detail", "Processing market data...");

    setText("predicted-price", "—");

    setText("predicted-change", "—");

    setText("prediction-date", "—");

    setText("trend", "—");

    try {

        const data = await fetchJSON(

            `/api/predict?ticker=${encodeURIComponent(ticker)}` +

            `&mode=${encodeURIComponent(mode)}`

        );

        if (version !== requestVersion) return;

        const change = Number(data.predicted_change);

        const changeText =

            (change > 0 ? "+" : "") +

            change.toFixed(2) + "%";

        const price = money(data.predicted_price);

        setText("last-price", money(data.last_price));

        setText("price-date", data.last_date);

        setText("predicted-price", price);

        setText("prediction-date", data.prediction_date);

        setText("predicted-change", changeText);

        setText("trend", data.trend);

        $("predicted-change").className =

            change > 0 ? "positive" :

            change < 0 ? "negative" : "";

        setText("forecast-price", price);

        setText(

            "forecast-detail",

            `${data.trend} · ${changeText} · ` +

            `Session: ${data.prediction_date}`

        );

        setText(

            "data-source",

            `${data.data_source} · ` +

            `${data.records_used} sessions · ` +

            `${data.feature_count} features`

        );

        const warnings = [

            data.warning,

            data.model_warning

        ].filter(Boolean);

        showWarning(warnings.join(" "));

        historicalData = data.market_data;

        drawHistoricalChart();

        setText(

            "market-source",

            `${data.data_source} · ` +

            `Data through ${data.last_date} · ` +

            `${data.currency} · Adjusted prices`

        );

    } catch (error) {

        if (version !== requestVersion) return;

        showWarning(error.message);

        setText("forecast-detail", "Prediction failed.");

    } finally {

        if (version === requestVersion) {

            button.disabled = false;

            button.textContent = "✦ Generate AI Prediction";

            $("stock-select").disabled = false;

            $("prediction-mode").disabled = false;

        }

    }

}


// ==========================================
// 6. LOAD SELECTED COMPANY
// ==========================================

async function loadStock() {

    currentTicker = $("stock-select").value;

    const ticker = currentTicker;

    const version = ++requestVersion;

    const stock = stocks[ticker];

    $("stock-select").disabled = true;

    $("predict-button").disabled = true;

    $("prediction-mode").disabled = true;

    showWarning("");

    setText("company-name", stock.name);

    setText(

        "company-meta",

        `${ticker} · ${stock.exchange} · ${stock.currency}`

    );

    [

        "last-price",

        "price-date",

        "predicted-price",

        "prediction-date",

        "predicted-change",

        "trend",

        "mae",

        "rmse",

        "mape",

        "r2",

        "directional-accuracy"

    ].forEach(id => setText(id, "—"));

    setText("forecast-price", "—");

    setText("forecast-detail", "Loading company...");

    setText("data-source", "");

    setText("test-period", "—");

    setText("market-source", "");

    setText("baseline-message", "");

    $("comparison-body").replaceChildren();

    $("download-report").removeAttribute("href");

    ["training-image", "error-image", "comparison-image"]

        .forEach(id => $(id).removeAttribute("src"));

    historicalData = null;

    Plotly.purge("historical-chart");

    Plotly.purge("prediction-chart");

    try {

        const encoded = encodeURIComponent(ticker);

        const [history, metrics, predictions] =

            await Promise.all([

                fetchJSON(`/api/historical?ticker=${encoded}`),

                fetchJSON(`/api/metrics?ticker=${encoded}`),

                fetchJSON(`/api/predictions?ticker=${encoded}`)

            ]);

        if (version !== requestVersion) return;

        historicalData = history;

        drawHistoricalChart();

        drawPredictionChart(predictions);

        displayMetrics(metrics);

        $("prediction-mode").value = "historical";

        await predictStock();

    } catch (error) {

        if (version !== requestVersion) return;

        showWarning(error.message);

        setText("forecast-detail", "Unable to load company.");

        $("stock-select").disabled = false;

        $("predict-button").disabled = false;

        $("prediction-mode").disabled = false;

    }

}


// ==========================================
// 7. ALL MODELS PERFORMANCE SUMMARY
// ==========================================

async function loadSummary() {

    try {

        const data = await fetchJSON("/api/summary");

        const body = $("summary-body");

        body.replaceChildren();

        data.forEach(stock => {

            const tr = document.createElement("tr");

            const values = [

                stock.Ticker,

                stock.Currency,

                number(stock.MAE, 4),

                number(stock.MAPE, 4) + "%",

                number(stock.R2),

                number(stock.Directional_Accuracy, 2) + "%",

                stock.Beats_Baseline_MAE ? "Yes" : "No"

            ];

            values.forEach((value, index) => {

                const td = document.createElement("td");

                td.textContent = value;

                if (index === 6) {

                    td.className =

                        stock.Beats_Baseline_MAE

                            ? "positive"

                            : "muted";

                }

                tr.appendChild(td);

            });

            body.appendChild(tr);

        });

        const trace = {

            type: "bar",

            x: data.map(stock => stock.Ticker),

            y: data.map(stock => stock.MAPE),

            marker: {

                color: data.map(stock =>

                    stock.Beats_Baseline_MAE

                        ? "#34d399"

                        : "#38bdf8"

                )

            },

            text: data.map(stock =>

                number(stock.MAPE, 2) + "%"

            ),

            textposition: "outside",

            cliponaxis: false,

            hovertemplate:

                "%{x}<br>MAPE: %{y:.4f}%<extra></extra>"

        };

        const layout = chartLayout("MAPE (%)");

        layout.margin.t = 40;

        layout.margin.b = 90;

        layout.xaxis.tickangle = -30;

        Plotly.react(

            "summary-chart",

            [trace],

            layout,

            chartConfig

        );

    } catch (error) {

        $("summary-chart").textContent =

            "Summary unavailable: " + error.message;

    }

}


// ==========================================
// 8. INITIALIZE DASHBOARD
// ==========================================

async function initializeDashboard() {

    try {

        stocks = await fetchJSON("/api/stocks");

        $("stock-select").addEventListener(

            "change",

            loadStock

        );

        $("period").addEventListener(

            "change",

            drawHistoricalChart

        );

        $("chart-type").addEventListener(

            "change",

            drawHistoricalChart

        );

        $("predict-button").addEventListener(

            "click",

            predictStock

        );

        await Promise.all([

            loadStock(),

            loadSummary()

        ]);

    } catch (error) {

        showWarning(error.message);

        setText(

            "forecast-detail",

            "Dashboard initialization failed."

        );

    }

}

document.addEventListener(

    "DOMContentLoaded",

    initializeDashboard

);
