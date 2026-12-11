
// ==========================================
// 1. GLOBAL VARIABLES
// ==========================================

let historicalData = null;


// ==========================================
// 2. CHART CONFIGURATION
// ==========================================

const chartLayout = {

    paper_bgcolor: "#131d30",

    plot_bgcolor: "#131d30",

    font: {
        color: "#cbd5e1"
    },

    margin: {
        l: 60,
        r: 20,
        t: 20,
        b: 45
    },

    xaxis: {

        gridcolor: "#26334a",

        rangeslider: {
            visible: false
        }

    },

    yaxis: {

        gridcolor: "#26334a",

        title: "Price (USD)"

    },

    legend: {

        orientation: "h"

    },

    hovermode: "x unified",

    autosize: true

};


const chartConfig = {

    responsive: true,

    displaylogo: false

};


// ==========================================
// 3. LOAD HISTORICAL STOCK DATA
// ==========================================

async function loadHistoricalData() {

    try {

        const response = await fetch(
            "/api/historical"
        );

        if (!response.ok) {

            throw new Error(
                "Historical data unavailable"
            );

        }

        historicalData = await response.json();

        drawHistoricalChart();

    } catch (error) {

        console.error(error);

    }

}


// ==========================================
// 4. DRAW HISTORICAL STOCK CHART
// ==========================================

function drawHistoricalChart() {

    if (!historicalData || !window.Plotly) {

        return;

    }

    const period =
        document.getElementById("period").value;

    const chartType =
        document.getElementById("chart-type").value;

    const length =
        historicalData.dates.length;

    const start = period === "all"

        ? 0

        : Math.max(
            0,
            length - Number(period)
        );

    const dates =
        historicalData.dates.slice(start);

    let trace;


    // Candlestick chart
    if (chartType === "candle") {

        trace = {

            x: dates,

            open: historicalData.open.slice(start),

            high: historicalData.high.slice(start),

            low: historicalData.low.slice(start),

            close: historicalData.prices.slice(start),

            type: "candlestick",

            name: "AAPL",

            increasing: {

                line: {
                    color: "#34d399"
                }

            },

            decreasing: {

                line: {
                    color: "#fb7185"
                }

            }

        };

    }


    // Line chart
    else {

        trace = {

            x: dates,

            y: historicalData.prices.slice(start),

            type: "scatter",

            mode: "lines",

            name: "Closing Price",

            line: {

                color: "#38bdf8",

                width: 2

            },

            fill: "tozeroy",

            fillcolor: "rgba(56,189,248,0.08)"

        };

    }

    const chart =
        document.getElementById("historical-chart");

    if (!chart.classList.contains("js-plotly-plot")) {

        chart.innerHTML = "";

    }

    Plotly.react(

        chart,

        [trace],

        chartLayout,

        chartConfig

    );

}


// ==========================================
// 5. ACTUAL VS PREDICTED CHART
// ==========================================

async function loadPredictionChart() {

    if (!window.Plotly) {

        return;

    }

    try {

        const response = await fetch(
            "/api/predictions"
        );

        if (!response.ok) {

            throw new Error(
                "Predictions unavailable"
            );

        }

        const data = await response.json();

        const traces = [

            {

                x: data.dates,

                y: data.actual,

                name: "Actual Price",

                type: "scatter",

                mode: "lines",

                line: {

                    color: "#38bdf8",

                    width: 2

                }

            },

            {

                x: data.dates,

                y: data.predicted,

                name: "LSTM Prediction",

                type: "scatter",

                mode: "lines",

                line: {

                    color: "#fb7185",

                    width: 2,

                    dash: "dash"

                }

            },

            {

                x: data.dates,

                y: data.baseline,

                name: "Baseline",

                type: "scatter",

                mode: "lines",

                visible: "legendonly",

                line: {

                    color: "#94a3b8"

                }

            }

        ];

        const chart =
            document.getElementById("prediction-chart");

        chart.innerHTML = "";

        Plotly.newPlot(

            chart,

            traces,

            chartLayout,

            chartConfig

        );

    } catch (error) {

        console.error(error);

    }

}


// ==========================================
// 6. GENERATE AI STOCK PREDICTION
// ==========================================

async function predictStock() {

    const button =
        document.getElementById("predict-button");

    const result =
        document.getElementById("forecast-result");

    const detail =
        document.getElementById("forecast-detail");

    const modeSelector =
        document.getElementById("prediction-mode");

    const mode = modeSelector.value;

    const source =
        document.getElementById("data-source");

    const warning =
        document.getElementById("prediction-warning");


    // Disable controls during prediction

    button.disabled = true;

    modeSelector.disabled = true;

    button.textContent =

        mode === "latest"

        ? "Fetching Market Data..."

        : "Analyzing Historical Data...";


    result.textContent =
        "Generating prediction...";

    detail.textContent = "";

    source.textContent = "";

    warning.textContent = "";


    try {

        const response = await fetch(

            "/api/predict?mode=" +

            encodeURIComponent(mode)

        );

        const data = await response.json();

        if (!response.ok || !data.success) {

            throw new Error(

                data.error || "Prediction failed"

            );

        }


        // Format prediction price

        const price =

            "$" + data.predicted_price.toFixed(2);


        // Format percentage change

        const change =

            (data.predicted_change >= 0 ? "+" : "") +

            data.predicted_change.toFixed(2) + "%";


        // Display prediction results

        result.textContent =

            "Predicted Closing Price: " + price;


        detail.textContent =

            "Predicted movement: " + change +

            " | Trend: " + data.trend +

            " | Data through: " + data.last_date;


        // Display data source

        source.textContent =

            "Data Source: " + data.data_source +

            " | Trading sessions used: " +

            data.records_used;


        // Display warnings

        warning.textContent = [

            data.warning,

            data.model_warning

        ].filter(Boolean).join(" ");


        // Update overview price

        document.getElementById(

            "last-price"

        ).textContent =

            "$" + data.last_price.toFixed(2);


        // Update overview date

        document.getElementById(

            "price-date"

        ).textContent =

            "Closing price on " + data.last_date;


        document.getElementById(

            "overview-date"

        ).textContent =

            data.data_source +

            " | Data through " +

            data.last_date +

            " | USD";


        // Update predicted price

        document.getElementById(

            "predicted-price"

        ).textContent = price;


        // Update predicted change

        const changeElement =

            document.getElementById(

                "predicted-change"

            );


        changeElement.textContent = change;


        changeElement.className =

            "value " +

            (data.predicted_change >= 0

                ? "positive"

                : "negative");


    } catch (error) {

        result.textContent =

            "Prediction failed: " + error.message;

    } finally {

        button.disabled = false;

        modeSelector.disabled = false;

        button.textContent =

            "Generate AI Prediction";

    }

}


// ==========================================
// 7. EVENT LISTENERS
// ==========================================

document.getElementById("period")

    .addEventListener(

        "change",

        drawHistoricalChart

    );


document.getElementById("chart-type")

    .addEventListener(

        "change",

        drawHistoricalChart

    );


// ==========================================
// 8. INITIALIZE DASHBOARD
// ==========================================

loadHistoricalData();

loadPredictionChart();
