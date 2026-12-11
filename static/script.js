
"use strict";

/* ==========================================================
   STOCKVISION AI 2.0
   Financial Intelligence Dashboard
   ========================================================== */

const $ = id => document.getElementById(id);

let stocks = {};
let historicalData = null;
let predictionData = null;
let summaryData = null;

let currentTicker = "AAPL";
let currentView = "overview";
let currentMarket = "all";

let requestVersion = 0;
let isBusy = false;

const chartConfig = {
    responsive: true,
    displaylogo: false,
    scrollZoom: false,
    modeBarButtonsToRemove: [
        "lasso2d",
        "select2d"
    ]
};


/* ==========================================================
   01. COMPANY IDENTITIES
   ========================================================== */

const companyIdentities = {

    "AAPL": {
        label: "Apple Inc.",
        mark: "A",
        color: "#b9bec8",
        background: "#292c35"
    },

    "MSFT": {
        label: "Microsoft Corporation",
        mark: "M",
        color: "#60a5fa",
        background: "#17304a"
    },

    "GOOGL": {
        label: "Alphabet Inc.",
        mark: "G",
        color: "#60a5fa",
        background: "#25304c"
    },

    "AMZN": {
        label: "Amazon",
        mark: "a",
        color: "#ffb454",
        background: "#3c2d1c"
    },

    "NVDA": {
        label: "NVIDIA Corporation",
        mark: "N",
        color: "#a3e635",
        background: "#293b1c"
    },

    "TSLA": {
        label: "Tesla Inc.",
        mark: "T",
        color: "#fb7185",
        background: "#43212d"
    },

    "RELIANCE.NS": {
        label: "Reliance Industries",
        mark: "R",
        color: "#e5c37c",
        background: "#3c3222"
    },

    "TCS.NS": {
        label: "Tata Consultancy Services",
        mark: "TCS",
        color: "#a5b4fc",
        background: "#292c50"
    },

    "INFY.NS": {
        label: "Infosys",
        mark: "I",
        color: "#7dd3fc",
        background: "#16384c"
    },

    "HDFCBANK.NS": {
        label: "HDFC Bank",
        mark: "H",
        color: "#93c5fd",
        background: "#20345c"
    }

};


/* ==========================================================
   02. GENERAL HELPERS
   ========================================================== */

async function fetchJSON(url) {

    const response = await fetch(url);

    const data = await response.json();

    if (!response.ok || data.success === false) {

        throw new Error(
            data.error || "Unable to complete request."
        );

    }

    return data;

}


function setText(id, value) {

    const element = $(id);

    if (element) {
        element.textContent = value;
    }

}


function number(value, digits = 4) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "—";
    }

    return Number(value).toFixed(digits);

}


function money(value, digits = 2) {

    if (
        value === null ||
        value === undefined ||
        !Number.isFinite(Number(value))
    ) {
        return "—";
    }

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

    ).format(Number(value));

}


function percent(value, digits = 2) {

    const formatted = number(value, digits);

    return formatted === "—"
        ? formatted
        : formatted + "%";

}


function formatDate(value) {

    if (!value) return "—";

    const date = new Date(
        String(value).slice(0, 10) + "T00:00:00"
    );

    if (Number.isNaN(date.getTime())) {
        return String(value);
    }

    return date.toLocaleDateString("en-GB", {

        day: "numeric",
        month: "short",
        year: "numeric"

    });

}


function createIcon(name) {

    const svg = document.createElementNS(
        "http://www.w3.org/2000/svg",
        "svg"
    );

    svg.setAttribute("class", "icon");

    svg.setAttribute("aria-hidden", "true");

    const use = document.createElementNS(
        "http://www.w3.org/2000/svg",
        "use"
    );

    use.setAttribute("href", `#icon-${name}`);

    svg.appendChild(use);

    return svg;

}


function showWarning(message = "") {

    const warning = $("prediction-warning");

    warning.textContent = message;

    warning.hidden = !message;

}


function showToast(message, type = "success") {

    const container = $("toast-container");

    const toast = document.createElement("div");

    toast.className = `toast ${type}`;

    toast.appendChild(
        createIcon(
            type === "error" ? "info" : "check"
        )
    );

    const text = document.createElement("span");

    text.textContent = message;

    toast.appendChild(text);

    container.appendChild(toast);

    setTimeout(() => {

        toast.remove();

    }, 3500);

}


function setBusy(busy, message = "Generating forecast...") {

    isBusy = busy;

    $("asset-trigger").disabled = busy;

    $("stock-select").disabled = busy;

    $("prediction-mode").disabled = busy;

    $("predict-button").disabled = busy;

    $("predict-button").classList.toggle(
        "is-loading",
        busy
    );

    const button = $("predict-button");

    button.replaceChildren();

    if (!busy) {

        button.appendChild(createIcon("zap"));

    }

    button.appendChild(

        document.createTextNode(

            busy ? message : "Generate forecast"

        )

    );

}


function getThemeColor(variable) {

    return getComputedStyle(document.body)

        .getPropertyValue(variable)

        .trim();

}


/* ==========================================================
   03. COMPANY LOGOS AND IDENTITIES
   ========================================================== */

function renderCompanyMark(element, ticker) {

    const identity = companyIdentities[ticker] || {

        mark: ticker.slice(0, 2),
        color: "#a78bfa",
        background: "#29243c"

    };

    element.replaceChildren();

    element.style.background = identity.background;

    element.style.color = identity.color;

    element.style.borderColor = "transparent";

    const fallback = () => {

        element.textContent = identity.mark;

        element.style.fontSize =
            identity.mark.length > 2
                ? "11px"
                : "20px";

    };

    const image = document.createElement("img");

    const filename = ticker

        .toLowerCase()

        .replaceAll(".", "-");

    image.src = `/static/logos/${filename}.svg`;

    image.alt = "";

    image.draggable = false;

    image.addEventListener(
        "error",
        fallback,
        { once: true }
    );

    element.appendChild(image);

}


function updateCompanyIdentity() {

    const stock = stocks[currentTicker];

    if (!stock) return;

    setText(
        "company-name",
        stock.name
    );

    setText(

        "company-meta",

        `${currentTicker} · ${stock.exchange} · ${stock.currency}`

    );

    renderCompanyMark(
        $("company-mark"),
        currentTicker
    );

}


/* ==========================================================
   04. PREMIUM SEARCHABLE COMPANY SELECTOR
   ========================================================== */

function renderAssetList() {

    const list = $("asset-list");

    const search = $("asset-search")

        .value

        .trim()

        .toLowerCase();

    list.replaceChildren();

    const exchanges = [

        {
            code: "NASDAQ",
            title: "UNITED STATES · NASDAQ"
        },

        {
            code: "NSE",
            title: "INDIA · NSE"
        }

    ];

    let totalResults = 0;

    exchanges.forEach(exchange => {

        if (

            currentMarket !== "all" &&

            currentMarket !== exchange.code

        ) {
            return;
        }

        const companies = Object.entries(stocks)

            .filter(([ticker, stock]) => {

                const searchable =

                    `${ticker} ${stock.name} ${stock.exchange}`

                        .toLowerCase();

                return (

                    stock.exchange === exchange.code &&

                    searchable.includes(search)

                );

            });

        if (!companies.length) return;

        const group = document.createElement("div");

        group.className = "asset-group-label";

        group.textContent = exchange.title;

        list.appendChild(group);

        companies.forEach(([ticker, stock]) => {

            totalResults++;

            const option = document.createElement("button");

            option.type = "button";

            option.className = "asset-option";

            if (ticker === currentTicker) {

                option.classList.add("selected");

            }

            option.dataset.ticker = ticker;

            option.setAttribute(

                "aria-pressed",

                String(ticker === currentTicker)

            );

            const logo = document.createElement("div");

            logo.className = "asset-logo";

            renderCompanyMark(logo, ticker);

            const info = document.createElement("div");

            info.className = "asset-option-info";

            const name = document.createElement("strong");

            name.textContent = stock.name;

            const symbol = document.createElement("small");

            symbol.textContent =

                `${ticker} · ${stock.currency}`;

            info.append(name, symbol);

            option.append(logo, info);

            if (ticker === currentTicker) {

                option.appendChild(createIcon("check"));

            } else {

                const tag = document.createElement("span");

                tag.className = "asset-exchange";

                tag.textContent = stock.exchange;

                option.appendChild(tag);

            }

            option.addEventListener("click", () => {

                selectCompany(ticker);

            });

            list.appendChild(option);

        });

    });

    if (!totalResults) {

        const empty = document.createElement("div");

        empty.className = "asset-empty";

        empty.textContent =

            "No matching assets. Try another company or ticker.";

        list.appendChild(empty);

    }

}


function openAssetSelector() {

    if (isBusy) return;

    $("asset-dropdown").hidden = false;

    $("asset-trigger").setAttribute(
        "aria-expanded",
        "true"
    );

    $("asset-search").value = "";

    currentMarket = "all";

    document.querySelectorAll(".market-filter")

        .forEach(button => {

            button.classList.toggle(

                "active",

                button.dataset.market === "all"

            );

        });

    renderAssetList();

    requestAnimationFrame(() => {

        $("asset-search").focus();

    });

}


function closeAssetSelector(restoreFocus = false) {

    $("asset-dropdown").hidden = true;

    $("asset-trigger").setAttribute(
        "aria-expanded",
        "false"
    );

    if (restoreFocus) {

        $("asset-trigger").focus();

    }

}


function selectCompany(ticker) {

    if (!stocks[ticker] || isBusy) return;

    closeAssetSelector(true);

    if (ticker === currentTicker) return;

    $("stock-select").value = ticker;

    $("stock-select").dispatchEvent(

        new Event("change")

    );

}


function initializeAssetSelector() {

    $("asset-trigger").addEventListener("click", () => {

        if ($("asset-dropdown").hidden) {

            openAssetSelector();

        } else {

            closeAssetSelector();

        }

    });

    $("asset-close").addEventListener("click", () => {

        closeAssetSelector(true);

    });

    $("global-search").addEventListener(

        "click",

        openAssetSelector

    );

    $("asset-search").addEventListener(

        "input",

        renderAssetList

    );

    document.querySelectorAll(".market-filter")

        .forEach(button => {

            button.addEventListener("click", () => {

                currentMarket = button.dataset.market;

                document.querySelectorAll(".market-filter")

                    .forEach(item => {

                        item.classList.toggle(

                            "active",

                            item === button

                        );

                    });

                renderAssetList();

            });

        });

    document.addEventListener("click", event => {

        if (

            !$("asset-picker").contains(event.target) &&

            !$("global-search").contains(event.target)

        ) {

            closeAssetSelector();

        }

    });

    document.addEventListener("keydown", event => {

        if (

            (event.ctrlKey || event.metaKey) &&

            event.key.toLowerCase() === "k"

        ) {

            event.preventDefault();

            openAssetSelector();

        }

        if (event.key === "Escape") {

            if (!$("asset-dropdown").hidden) {

                closeAssetSelector(true);

            }

        }

    });

    $("asset-search").addEventListener("keydown", event => {

        const options = [

            ...$("asset-list").querySelectorAll(".asset-option")

        ];

        if (!options.length) return;

        if (event.key === "ArrowDown") {

            event.preventDefault();

            options[0].focus();

        }

        if (event.key === "Enter") {

            event.preventDefault();

            options[0].click();

        }

    });

    $("asset-list").addEventListener("keydown", event => {

        const options = [

            ...$("asset-list").querySelectorAll(".asset-option")

        ];

        const index = options.indexOf(document.activeElement);

        if (event.key === "ArrowDown") {

            event.preventDefault();

            options[Math.min(index + 1, options.length - 1)]

                ?.focus();

        }

        if (event.key === "ArrowUp") {

            event.preventDefault();

            if (index <= 0) {

                $("asset-search").focus();

            } else {

                options[index - 1]?.focus();

            }

        }

    });

}


/* ==========================================================
   05. APPLICATION NAVIGATION
   ========================================================== */

const views = {

    overview: {

        breadcrumb: "Overview",

        title: "Market overview",

        description:
            "Explore market movements, model insights and AI-powered forecasts."

    },

    market: {

        breadcrumb: "Market Analysis",

        title: "Market analysis",

        description:
            "Explore historical prices, candlesticks and technical indicators."

    },

    forecast: {

        breadcrumb: "AI Forecast",

        title: "AI forecasting",

        description:
            "Generate next-session predictions using deep learning."

    },

    performance: {

        breadcrumb: "Model Performance",

        title: "Model performance",

        description:
            "Evaluate prediction errors, validation results and model benchmarks."

    },

    comparison: {

        breadcrumb: "Stock Comparison",

        title: "Cross-stock analytics",

        description:
            "Compare individually trained models across global equities."

    },

    about: {

        breadcrumb: "About Platform",

        title: "About StockVision AI",

        description:
            "Discover the technology and team behind the platform."

    }

};


function resizeVisibleCharts() {

    requestAnimationFrame(() => {

        [

            "historical-chart",

            "volume-chart",

            "prediction-chart",

            "summary-chart"

        ].forEach(id => {

            const element = $(id);

            if (

                element &&

                element.offsetWidth > 0 &&

                element._fullLayout

            ) {

                Plotly.Plots.resize(element);

            }

        });

    });

}


function renderCurrentView() {

    if (

        currentView === "overview" ||

        currentView === "market"

    ) {

        drawHistoricalChart();

    }

    if (currentView === "forecast" && predictionData) {

        drawPredictionChart(predictionData);

    }

    if (currentView === "comparison" && summaryData) {

        drawSummaryChart(summaryData);

    }

    resizeVisibleCharts();

}


function navigateTo(view, updateHash = true) {

    if (!views[view]) {

        view = "overview";

    }

    currentView = view;

    closeAssetSelector();

    const tradingGrid = document.querySelector(".trading-grid");

    const marketPanel = $("market-panel");

    const forecastPanel = $("forecast-panel");

    tradingGrid.append(marketPanel, forecastPanel);

    if (view === "market") {

        $("market-view-content").appendChild(marketPanel);

    }

    if (view === "forecast") {

        $("forecast-view-content").appendChild(forecastPanel);

    }

    document.querySelectorAll(".dashboard-view")

        .forEach(section => {

            const active = section.id === view;

            section.hidden = !active;

            section.classList.toggle("active", active);

        });

    document.querySelectorAll(".nav-link")

        .forEach(link => {

            const active = link.dataset.view === view;

            link.classList.toggle("active", active);

            if (active) {

                link.setAttribute("aria-current", "page");

            } else {

                link.removeAttribute("aria-current");

            }

        });

    setText(

        "breadcrumb-current",

        views[view].breadcrumb

    );

    setText("page-title", views[view].title);

    setText("page-description", views[view].description);

    $("asset-picker").closest(".asset-toolbar").hidden =

        view === "about" || view === "comparison";

    if (updateHash) {

        history.replaceState(null, "", `#${view}`);

    }

    document.body.classList.remove("mobile-sidebar-open");

    window.scrollTo({

        top: 0,

        behavior: "instant"

    });

    renderCurrentView();

}


function initializeNavigation() {

    document.querySelectorAll(".nav-link")

        .forEach(link => {

            link.addEventListener("click", event => {

                event.preventDefault();

                navigateTo(link.dataset.view);

            });

        });

    window.addEventListener("hashchange", () => {

        navigateTo(

            location.hash.slice(1) || "overview",

            false

        );

    });

    navigateTo(

        location.hash.slice(1) || "overview",

        false

    );

}


/* ==========================================================
   06. THEME, SIDEBAR AND FULLSCREEN
   ========================================================== */

function applyTheme(theme) {

    document.body.dataset.theme = theme;

    try {

        localStorage.setItem(

            "stockvision-theme",

            theme

        );

    } catch (_) {

        // Continue when browser storage is unavailable.

    }

    $("theme-toggle").title =

        theme === "light"

            ? "Switch to dark mode"

            : "Switch to light mode";

    $("theme-toggle").setAttribute(

        "aria-pressed",

        String(theme === "light")

    );

    renderCurrentView();

    drawSparkline();

}


function initializeTheme() {

    let theme = "dark";

    try {

        theme =

            localStorage.getItem("stockvision-theme") ||

            "dark";

    } catch (_) {

        // Use dark mode by default.

    }

    applyTheme(theme === "light" ? "light" : "dark");

    $("theme-toggle").addEventListener("click", () => {

        const nextTheme =

            document.body.dataset.theme === "light"

                ? "dark"

                : "light";

        applyTheme(nextTheme);

        showToast(

            nextTheme === "light"

                ? "Light mode enabled"

                : "Dark mode enabled"

        );

    });

}


function initializeSidebar() {

    $("sidebar-toggle").addEventListener("click", () => {

        if (window.innerWidth <= 600) {

            document.body.classList.toggle(

                "mobile-sidebar-open"

            );

        } else if (window.innerWidth <= 900) {

            showToast("Compact navigation is enabled.");

        } else {

            document.body.classList.toggle(

                "sidebar-collapsed"

            );

        }

        setTimeout(resizeVisibleCharts, 280);

    });

    document.querySelectorAll(".nav-link")

        .forEach(link => {

            link.title = link.textContent.trim();

        });

}


async function toggleFullscreen(element) {

    try {

        if (document.fullscreenElement) {

            await document.exitFullscreen();

        } else if (element.requestFullscreen) {

            await element.requestFullscreen();

        } else {

            showToast(

                "Fullscreen is unavailable in this browser.",

                "error"

            );

        }

    } catch (error) {

        showToast(error.message, "error");

    }

}


function initializeFullscreen() {

    $("fullscreen-toggle").addEventListener("click", () => {

        toggleFullscreen(document.documentElement);

    });

    $("expand-chart").addEventListener("click", () => {

        toggleFullscreen($("market-panel"));

    });

    document.addEventListener("fullscreenchange", () => {

        setTimeout(resizeVisibleCharts, 150);

    });

}


/* ==========================================================
   07. DATE DISPLAY
   ========================================================== */

function updateDate() {

    const date = new Date();

    setText(

        "current-date",

        date.toLocaleDateString("en-GB", {

            weekday: "short",

            day: "numeric",

            month: "short",

            year: "numeric"

        })

    );

}


/* ==========================================================
   08. PROFESSIONAL PLOTLY CHART DESIGN
   ========================================================== */

function chartLayout(yTitle = "", height = 340) {

    const muted = getThemeColor("--muted");

    const border = getThemeColor("--border");

    const surface = getThemeColor("--surface");

    const text = getThemeColor("--text");

    return {

        autosize: true,

        height: height,

        paper_bgcolor: "rgba(0,0,0,0)",

        plot_bgcolor: "rgba(0,0,0,0)",

        font: {

            color: muted,

            family: "Inter, Segoe UI, sans-serif",

            size: 10

        },

        margin: {

            l: 58,

            r: 20,

            t: 35,

            b: 42

        },

        xaxis: {

            gridcolor: border,

            linecolor: border,

            zeroline: false,

            showline: false,

            tickfont: {

                size: 10

            },

            rangeslider: {

                visible: false

            }

        },

        yaxis: {

            title: {

                text: yTitle,

                font: {

                    size: 10

                }

            },

            gridcolor: border,

            zeroline: false,

            showline: false,

            autorange: true,

            tickfont: {

                size: 10

            }

        },

        legend: {

            orientation: "h",

            x: 0,

            y: 1.13,

            font: {

                size: 10

            }

        },

        hovermode: "closest",

        hoverlabel: {

            bgcolor: surface,

            bordercolor: border,

            font: {

                color: text,

                family: "Inter, Segoe UI, sans-serif",

                size: 12

            }

        }

    };

}


/* ==========================================================
   09. HISTORICAL MARKET CHART
   ========================================================== */

function drawHistoricalChart() {

    if (!historicalData) return;

    if (!$("historical-chart").offsetWidth) return;

    const period = $("period").value;

    const chartType = $("chart-type").value;

    const green = getThemeColor("--green");

    const red = getThemeColor("--red");

    const purple = getThemeColor("--primary");

    const start = period === "all"

        ? 0

        : Math.max(

            0,

            historicalData.dates.length - Number(period)

        );

    const dates = historicalData.dates.slice(start);

    const prices = historicalData.prices.slice(start);

    const open = historicalData.open.slice(start);

    let trace;

    if (chartType === "candle") {

        trace = {

            type: "candlestick",

            x: dates,

            open: open,

            high: historicalData.high.slice(start),

            low: historicalData.low.slice(start),

            close: prices,

            increasing: {

                line: {

                    color: green,

                    width: 1

                },

                fillcolor: green

            },

            decreasing: {

                line: {

                    color: red,

                    width: 1

                },

                fillcolor: red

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

                color: purple,

                width: 2

            },

            fill: "tozeroy",

            fillcolor: "rgba(139,92,246,0.06)",

            hovertemplate:

                "%{x}<br>Close: %{y:,.2f}<extra></extra>"

        };

        // Avoid forcing the price axis to zero.

        trace.fill = "none";

    }

    const traces = [trace];

    if ($("show-average").checked) {

        const allPrices = historicalData.prices;

        const average = allPrices.map((_, index) => {

            if (index < 19) return null;

            const window = allPrices.slice(

                index - 19,

                index + 1

            );

            return window.reduce(

                (sum, value) => sum + Number(value),

                0

            ) / 20;

        });

        traces.push({

            type: "scatter",

            mode: "lines",

            x: dates,

            y: average.slice(start),

            name: "SMA 20",

            line: {

                color: "#e5b96f",

                width: 1.5

            },

            hovertemplate:

                "SMA 20: %{y:,.2f}<extra></extra>"

        });

    }

    const height =

        currentView === "market" ? 460 : 340;

    const layout = chartLayout(

        stocks[currentTicker]?.currency || "",

        height

    );

    layout.xaxis.type = "date";

    layout.xaxis.rangebreaks = [

        {

            bounds: ["sat", "mon"]

        }

    ];

    layout.dragmode = "pan";

    Plotly.react(

        "historical-chart",

        traces,

        layout,

        chartConfig

    );

    $("volume-chart").hidden =

        !$("show-volume").checked;

    if ($("show-volume").checked) {

        const volumeLayout = chartLayout("Volume", 125);

        volumeLayout.margin.t = 5;

        volumeLayout.margin.b = 30;

        volumeLayout.showlegend = false;

        volumeLayout.xaxis.type = "date";

        volumeLayout.xaxis.rangebreaks = [

            {

                bounds: ["sat", "mon"]

            }

        ];

        volumeLayout.yaxis.tickformat = ".2s";

        const colors = prices.map((price, index) => {

            return price >= open[index]

                ? "rgba(52,211,153,0.45)"

                : "rgba(251,113,133,0.45)";

        });

        Plotly.react(

            "volume-chart",

            [

                {

                    type: "bar",

                    x: dates,

                    y: historicalData.volume.slice(start),

                    marker: {

                        color: colors

                    },

                    name: "Volume",

                    hovertemplate:

                        "%{x}<br>Volume: %{y:,.0f}<extra></extra>"

                }

            ],

            volumeLayout,

            chartConfig

        );

    }

}


/* ==========================================================
   10. REAL DATA SPARKLINE
   ========================================================== */

function drawSparkline() {

    const container = $("price-sparkline");

    container.replaceChildren();

    if (!historicalData?.prices?.length) return;

    const prices = historicalData.prices

        .slice(-30)

        .map(Number)

        .filter(Number.isFinite);

    if (prices.length < 2) return;

    const min = Math.min(...prices);

    const max = Math.max(...prices);

    const range = max - min || 1;

    const width = 130;

    const height = 36;

    const points = prices.map((price, index) => {

        const x =

            2 + index / (prices.length - 1) * (width - 4);

        const y =

            height - 3 -

            (price - min) / range * (height - 6);

        return `${x.toFixed(2)},${y.toFixed(2)}`;

    }).join(" ");

    const svg = document.createElementNS(

        "http://www.w3.org/2000/svg",

        "svg"

    );

    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

    svg.setAttribute("aria-hidden", "true");

    const line = document.createElementNS(

        "http://www.w3.org/2000/svg",

        "polyline"

    );

    line.setAttribute("points", points);

    line.setAttribute("fill", "none");

    line.setAttribute(

        "stroke",

        prices.at(-1) >= prices[0]

            ? getThemeColor("--green")

            : getThemeColor("--red")

    );

    line.setAttribute("stroke-width", "1.8");

    line.setAttribute("stroke-linecap", "round");

    line.setAttribute("stroke-linejoin", "round");

    svg.appendChild(line);

    container.appendChild(svg);

}


/* ==========================================================
   11. CUSTOM CHART CONTROLS
   ========================================================== */

function initializeChartControls() {

    document.querySelectorAll("[data-period]")

        .forEach(button => {

            button.addEventListener("click", () => {

                $("period").value = button.dataset.period;

                document.querySelectorAll("[data-period]")

                    .forEach(item => {

                        item.classList.toggle(

                            "active",

                            item === button

                        );

                    });

                drawHistoricalChart();

            });

        });

    document.querySelectorAll("[data-chart]")

        .forEach(button => {

            button.addEventListener("click", () => {

                $("chart-type").value = button.dataset.chart;

                document.querySelectorAll("[data-chart]")

                    .forEach(item => {

                        item.classList.toggle(

                            "active",

                            item === button

                        );

                    });

                drawHistoricalChart();

            });

        });

    [

        "period",

        "chart-type",

        "show-average",

        "show-volume"

    ].forEach(id => {

        $(id).addEventListener(

            "change",

            drawHistoricalChart

        );

    });

}


/* ==========================================================
   12. ACTUAL VS PREDICTED PRICE CHART
   ========================================================== */

function drawPredictionChart(data) {

    if (!$("prediction-chart").offsetWidth) return;

    const traces = [

        {

            x: data.dates,

            y: data.actual,

            type: "scatter",

            mode: "lines",

            name: "Actual price",

            line: {

                color: getThemeColor("--green"),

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

                color: getThemeColor("--primary"),

                width: 2,

                dash: "dot"

            }

        },

        {

            x: data.dates,

            y: data.baseline,

            type: "scatter",

            mode: "lines",

            name: "Persistence baseline",

            line: {

                color: getThemeColor("--muted"),

                width: 1.5

            },

            visible: "legendonly"

        }

    ];

    const layout = chartLayout(

        stocks[currentTicker]?.currency || "",

        400

    );

    Plotly.react(

        "prediction-chart",

        traces,

        layout,

        chartConfig

    );

}


/* ==========================================================
   13. MODEL PERFORMANCE METRICS
   ========================================================== */

function appendTableRow(body, values, classes = {}) {

    const row = document.createElement("tr");

    values.forEach((value, index) => {

        const cell = document.createElement("td");

        cell.textContent = value;

        if (classes[index]) {

            cell.className = classes[index];

        }

        row.appendChild(cell);

    });

    body.appendChild(row);

}


function displayMetrics(metrics) {

    setText("mae", money(metrics.mae));

    setText("rmse", money(metrics.rmse));

    setText("mape", percent(metrics.mape));

    setText("overview-mape", percent(metrics.mape));

    setText("r2", number(metrics.r2));

    setText(

        "directional-accuracy",

        percent(metrics.directional_accuracy)

    );

    setText(

        "test-period",

        `${formatDate(metrics.test_start_date)} — ` +

        `${formatDate(metrics.test_end_date)} · ` +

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

            percent(metrics.mape, 4),

            percent(metrics.baseline_mape, 4),

            original ? percent(original.mape, 4) : "—"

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

        appendTableRow(body, row);

    });

    const improvement =

        Number(metrics.baseline_mae) > 0

            ? (

                (

                    metrics.baseline_mae - metrics.mae

                ) / metrics.baseline_mae

            ) * 100

            : 0;

    if (metrics.beats_baseline) {

        setText(

            "baseline-message",

            `The advanced LSTM reduced MAE by ` +

            `${improvement.toFixed(2)}% compared with ` +

            `the persistence baseline on this test dataset.`

        );

    } else {

        setText(

            "baseline-message",

            "The persistence baseline achieved lower or equal MAE. " +

            "The LSTM did not demonstrate superior MAE performance " +

            "on this test dataset."

        );

    }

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


/* ==========================================================
   14. AI FORECAST ENGINE
   ========================================================== */

async function predictStock(notify = true) {

    const version = ++requestVersion;

    const ticker = currentTicker;

    const mode = $("prediction-mode").value;

    setBusy(true);

    showWarning();

    setText("forecast-price", "—");

    setText(

        "forecast-detail",

        "Analyzing market data and running LSTM inference..."

    );

    [

        "predicted-price",

        "prediction-date",

        "predicted-change",

        "trend"

    ].forEach(id => {

        setText(id, "—");

    });

    $("predicted-change").className = "";

    try {

        const data = await fetchJSON(

            `/api/predict?ticker=${encodeURIComponent(ticker)}` +

            `&mode=${encodeURIComponent(mode)}`

        );

        if (version !== requestVersion) return;

        const change = Number(data.predicted_change);

        const changeText =

            (change > 0 ? "+" : "") +

            change.toFixed(4) + "%";

        const predictedPrice = money(data.predicted_price);

        setText(

            "last-price",

            money(data.last_price)

        );

        setText(

            "price-date",

            formatDate(data.last_date)

        );

        setText(

            "predicted-price",

            predictedPrice

        );

        setText(

            "prediction-date",

            formatDate(data.prediction_date)

        );

        setText(

            "predicted-change",

            changeText

        );

        setText("trend", data.trend);

        $("predicted-change").className =

            change > 0

                ? "positive"

                : change < 0

                    ? "negative"

                    : "";

        setText("forecast-price", predictedPrice);

        setText(

            "forecast-detail",

            `${data.trend} · ${changeText} · ` +

            `${formatDate(data.prediction_date)}`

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

        if (data.market_data) {

            historicalData = data.market_data;

        }

        setText(

            "market-source",

            `${data.data_source} · ` +

            `Data through ${formatDate(data.last_date)} · ` +

            `${data.currency} · Adjusted prices`

        );

        drawHistoricalChart();

        drawSparkline();

        if (notify) {

            showToast(

                warnings.length

                    ? "Forecast generated. Review the data source and warnings."

                    : `${ticker} forecast generated successfully.`

            );

        }

    } catch (error) {

        if (version !== requestVersion) return;

        showWarning(error.message);

        setText(

            "forecast-detail",

            "Unable to generate forecast. Please try again."

        );

        showToast(error.message, "error");

    } finally {

        if (version === requestVersion) {

            setBusy(false);

        }

    }

}


/* ==========================================================
   15. LOAD SELECTED COMPANY
   ========================================================== */

async function loadStock() {

    currentTicker = $("stock-select").value;

    const ticker = currentTicker;

    const version = ++requestVersion;

    if (!stocks[ticker]) {

        showToast("Unsupported company.", "error");

        return;

    }

    setBusy(true, "Loading company...");

    showWarning();

    updateCompanyIdentity();

    renderAssetList();

    const resetIds = [

        "last-price",

        "price-date",

        "predicted-price",

        "prediction-date",

        "predicted-change",

        "trend",

        "overview-mape",

        "mae",

        "rmse",

        "mape",

        "r2",

        "directional-accuracy",

        "forecast-price",

        "test-period"

    ];

    resetIds.forEach(id => {

        setText(id, "—");

    });

    $("predicted-change").className = "";

    setText(

        "forecast-detail",

        "Loading company data and trained model..."

    );

    setText("data-source", "");

    setText("market-source", "");

    setText("baseline-message", "");

    $("comparison-body").replaceChildren();

    $("price-sparkline").replaceChildren();

    $("download-report").removeAttribute("href");

    [

        "training-image",

        "error-image",

        "comparison-image"

    ].forEach(id => {

        $(id).removeAttribute("src");

    });

    historicalData = null;

    predictionData = null;

    [

        "historical-chart",

        "volume-chart",

        "prediction-chart"

    ].forEach(id => {

        Plotly.purge($(id));

    });

    try {

        const encoded = encodeURIComponent(ticker);

        const [history, metrics, predictions] =

            await Promise.all([

                fetchJSON(

                    `/api/historical?ticker=${encoded}`

                ),

                fetchJSON(

                    `/api/metrics?ticker=${encoded}`

                ),

                fetchJSON(

                    `/api/predictions?ticker=${encoded}`

                )

            ]);

        if (version !== requestVersion) return;

        historicalData = history;

        predictionData = predictions;

        displayMetrics(metrics);

        drawHistoricalChart();

        drawSparkline();

        if (currentView === "forecast") {

            drawPredictionChart(predictions);

        }

        $("prediction-mode").value = "historical";

        await predictStock(false);

    } catch (error) {

        if (version !== requestVersion) return;

        showWarning(error.message);

        setText(

            "forecast-detail",

            "Unable to load company data."

        );

        showToast(error.message, "error");

        setBusy(false);

    }

}


/* ==========================================================
   16. CROSS-STOCK ANALYTICS
   ========================================================== */

function drawSummaryChart(data) {

    if (!$("summary-chart").offsetWidth) return;

    const sorted = [...data].sort(

        (a, b) => Number(a.MAPE) - Number(b.MAPE)

    );

    const trace = {

        type: "bar",

        orientation: "h",

        y: sorted.map(stock => stock.Ticker),

        x: sorted.map(stock => stock.MAPE),

        marker: {

            color: sorted.map(stock =>

                stock.Beats_Baseline_MAE

                    ? getThemeColor("--green")

                    : getThemeColor("--primary")

            )

        },

        text: sorted.map(stock =>

            percent(stock.MAPE)

        ),

        textposition: "outside",

        textfont: {

            color: getThemeColor("--text-secondary"),

            size: 11

        },

        cliponaxis: false,

        hovertemplate:

            "%{y}<br>MAPE: %{x:.4f}%<extra></extra>"

    };

    const layout = chartLayout("", 420);

    layout.margin.l = 115;

    layout.margin.r = 65;

    layout.margin.t = 15;

    layout.margin.b = 45;

    layout.xaxis.title = {

        text: "Mean Absolute Percentage Error (%)"

    };

    layout.xaxis.rangemode = "tozero";

    layout.yaxis.autorange = "reversed";

    layout.yaxis.type = "category";

    layout.yaxis.categoryorder = "array";

    layout.yaxis.categoryarray =

        sorted.map(stock => stock.Ticker);

    layout.yaxis.showgrid = false;

    layout.showlegend = false;

    layout.bargap = 0.42;

    Plotly.react(

        "summary-chart",

        [trace],

        layout,

        chartConfig

    );

}


async function loadSummary() {

    try {

        const data = await fetchJSON("/api/summary");

        summaryData = data;

        const body = $("summary-body");

        body.replaceChildren();

        const sorted = [...data].sort(

            (a, b) => Number(a.MAPE) - Number(b.MAPE)

        );

        sorted.forEach(stock => {

            appendTableRow(

                body,

                [

                    stock.Ticker,

                    stock.Currency,

                    number(stock.MAE, 4),

                    percent(stock.MAPE, 4),

                    number(stock.R2),

                    percent(stock.Directional_Accuracy),

                    stock.Beats_Baseline_MAE ? "Yes" : "No"

                ],

                {

                    6: stock.Beats_Baseline_MAE

                        ? "positive"

                        : "muted"

                }

            );

        });

        if (currentView === "comparison") {

            drawSummaryChart(data);

        }

    } catch (error) {

        setText(

            "summary-chart",

            "Summary unavailable: " + error.message

        );

        showToast(

            "Unable to load cross-stock analytics.",

            "error"

        );

    }

}


/* ==========================================================
   17. INITIALIZE APPLICATION
   ========================================================== */

async function initializeDashboard() {

    try {

        updateDate();

        initializeNavigation();

        initializeTheme();

        initializeSidebar();

        initializeFullscreen();

        initializeAssetSelector();

        initializeChartControls();

        setBusy(true, "Initializing platform...");

        stocks = await fetchJSON("/api/stocks");

        if (!Object.keys(stocks).length) {

            throw new Error("No supported stocks were returned.");

        }

        const select = $("stock-select");

        select.replaceChildren();

        ["NASDAQ", "NSE"].forEach(exchange => {

            const group = document.createElement("optgroup");

            group.label = exchange;

            Object.entries(stocks)

                .filter(([_, stock]) => {

                    return stock.exchange === exchange;

                })

                .forEach(([ticker, stock]) => {

                    const option = document.createElement("option");

                    option.value = ticker;

                    option.textContent =

                        `${stock.name} (${ticker})`;

                    group.appendChild(option);

                });

            if (group.children.length) {

                select.appendChild(group);

            }

        });

        currentTicker = stocks.AAPL

            ? "AAPL"

            : Object.keys(stocks)[0];

        select.value = currentTicker;

        select.addEventListener("change", loadStock);

        $("predict-button").addEventListener("click", () => {

            if (!isBusy) {

                predictStock(true);

            }

        });

        updateCompanyIdentity();

        renderAssetList();

        await Promise.all([

            loadStock(),

            loadSummary()

        ]);

        renderCurrentView();

    } catch (error) {

        showWarning(error.message);

        setText(

            "forecast-detail",

            "Dashboard initialization failed."

        );

        showToast(error.message, "error");

        setBusy(false);

    }

}


document.addEventListener(

    "DOMContentLoaded",

    initializeDashboard

);


/* ==========================================================
   END OF STOCKVISION AI 2.0
   ========================================================== */
