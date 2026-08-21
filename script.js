let stockChart = null;


// -----------------------------------------------
// SET STOCK SYMBOL
// -----------------------------------------------

function setStock(symbol) {

    document.getElementById("stockSymbol").value = symbol;

    predictStock();
}


// -----------------------------------------------
// PREDICT STOCK
// -----------------------------------------------

async function predictStock() {

    const input =
        document.getElementById("stockSymbol");

    const button =
        document.getElementById("predictBtn");

    const loading =
        document.getElementById("loading");

    const errorBox =
        document.getElementById("errorBox");


    const symbol =
        input.value.trim().toUpperCase();


    if (!symbol) {

        showError(
            "Please enter a stock symbol."
        );

        return;
    }


    // Loading state

    loading.classList.remove("hidden");

    errorBox.classList.add("hidden");

    button.disabled = true;

    button.innerText = "Analyzing...";


    try {

        const response =
            await fetch("/predict", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    symbol: symbol
                })

            });


        const result =
            await response.json();


        if (!result.success) {

            throw new Error(
                result.error
            );

        }


        // Update cards

        document.getElementById(
            "currentPrice"
        ).innerText =
            "$" + result.current_price;


        document.getElementById(
            "predictedPrice"
        ).innerText =
            "$" + result.predicted_price;


        const changeElement =
            document.getElementById(
                "changePercent"
            );


        const change =
            result.change_percent;


        changeElement.innerText =
            (change >= 0 ? "+" : "") +
            change +
            "%";


        changeElement.style.color =
            change >= 0
                ? "#4ade80"
                : "#f87171";


        document.getElementById(
            "r2Score"
        ).innerText =
            result.r2;


        document.getElementById(
            "stockName"
        ).innerText =
            result.symbol;


        // Draw chart

        createChart(
            result.dates,
            result.prices,
            result.symbol
        );


    } catch (error) {

        showError(
            error.message
        );

    } finally {

        loading.classList.add("hidden");

        button.disabled = false;

        button.innerText = "Predict";

    }

}


// -----------------------------------------------
// CREATE CHART
// -----------------------------------------------

function createChart(
    dates,
    prices,
    symbol
) {

    const ctx =
        document
            .getElementById("stockChart")
            .getContext("2d");


    if (stockChart) {

        stockChart.destroy();

    }


    stockChart =
        new Chart(ctx, {

            type: "line",

            data: {

                labels: dates,

                datasets: [

                    {

                        label:
                            symbol +
                            " Closing Price",

                        data: prices,

                        borderWidth: 2,

                        pointRadius: 0,

                        tension: 0.35,

                        fill: true,

                        backgroundColor:
                            "rgba(34,197,94,0.08)",

                        borderColor:
                            "#22c55e"

                    }

                ]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                interaction: {

                    mode: "index",

                    intersect: false

                },

                plugins: {

                    legend: {

                        labels: {

                            color: "#93a4b8"

                        }

                    }

                },

                scales: {

                    x: {

                        ticks: {

                            color: "#65758a",

                            maxTicksLimit: 8

                        },

                        grid: {

                            color:
                                "rgba(255,255,255,0.04)"

                        }

                    },

                    y: {

                        ticks: {

                            color: "#65758a"

                        },

                        grid: {

                            color:
                                "rgba(255,255,255,0.04)"

                        }

                    }

                }

            }

        });

}


// -----------------------------------------------
// ERROR MESSAGE
// -----------------------------------------------

function showError(message) {

    const errorBox =
        document.getElementById(
            "errorBox"
        );

    errorBox.innerText =
        "⚠ " + message;

    errorBox.classList.remove(
        "hidden"
    );

}


// -----------------------------------------------
// ENTER KEY
// -----------------------------------------------

document
    .getElementById("stockSymbol")
    .addEventListener(
        "keypress",
        function(event) {

            if (event.key === "Enter") {

                predictStock();

            }

        }
    );