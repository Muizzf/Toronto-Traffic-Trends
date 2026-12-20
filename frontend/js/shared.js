const BASE_URL = "http://127.0.0.1:5000/api";

const ORANGE = "#e08207";
const BLUE = "#4dabf7";
const RED = "#ff6b6b";
const YELLOW = "#ffd53b";
const GREEN = "#69db7c";
const GREY = "#868e96";

// if flask sent { "0": 15, "1": 8, "2": 3 }
// then Object.keys → ["0","1","2"]
// Object.values → [15,8,3]

//optional 5th argument for extra chart settings:
//   color       change bar colours
//   datasets    show multiple sets of data
//   horizontal  turn bars sideways
//   suffix      add text after numbers (%)
//   log         adjust scale for very different values
//   zero        start the y-axis at 0
//   y2          add a second y-axis on the right
//   yTitle      add a title to the left y-axis
//   small       make chart points smaller
//   legend      hide the chart legend (false)

function createChart(canvasId, label, dataObj, type = "bar", extra = {}) {
    const ctx = document.getElementById(canvasId);

    const labels = dataObj.labels || Object.keys(dataObj);
    const values = dataObj.values || Object.values(dataObj);

    const series = extra.datasets || [{ label: label, data: values, color: extra.color }];
    const suffix = extra.suffix || "";

    const datasets = series.map(s => {
        const color = s.color || ORANGE;

        return {
            type: s.type || type,
            label: s.label,
            data: s.data,
            yAxisID: s.yAxisID || "y",

            //when the lines and bars share a chart, draw the lines on top of the bars
            order: (s.type || type) === "line" ? 0 : 1,

            backgroundColor: color,
            borderColor: color,
            borderWidth: 2,
            borderRadius: 6,

            // lines smoother
            tension: 0.4,

            //better visuals for line charts
            pointRadius: extra.small ? 0 : 4.5,
            pointHoverRadius: extra.small ? 5 : 7,
            pointBackgroundColor: "#fff",
            pointBorderColor: color,
        };
    });

    const axisTitle = text => ({
        display: Boolean(text),
        text: text,
        color: "#8c8c8c",
        font: { family: "Inter", size: 12 }
    });

    const valueAxis = {
        type: extra.log ? "logarithmic" : "linear",
        //bars always start at 0
        beginAtZero: extra.zero !== undefined ? extra.zero : type === "bar",
        title: axisTitle(extra.yTitle),
        grid: {
            color: "#e0820718" 
        },
        ticks: {
            color: "#aaa",
            font: { size: 12 },
            callback: value => {
                //on log scales, only show labels like 10, 100, 1,000
                if (extra.log && !Number.isInteger(Math.log10(value))) return null;
                return formatNumber(value) + suffix;
            }
        }
    };

    const categoryAxis = {
        //hide grid lines
        grid: {
            display: false,
        },
        ticks: {
            color: "#aaa",
            font: { size: 12 }
        }
    };

    const scales = extra.horizontal
        ? { x: valueAxis, y: categoryAxis }
        : { x: categoryAxis, y: valueAxis };

    if (extra.y2) {
        scales.y2 = {
            position: "right",
            beginAtZero: true,
            title: axisTitle(extra.y2.title),
            grid: { display: false },
            ticks: {
                color: "#aaa",
                font: { size: 12 },
                callback: value => formatNumber(value) + (extra.y2.suffix || "")
            }
        };
    }

    return new Chart(ctx, {
        type: type,
        data: {
            labels: labels,
            datasets: datasets
        },

        options: {
            indexAxis: extra.horizontal ? "y" : "x",
            interaction: {
                mode: "index",
                intersect: false
            },
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: extra.legend !== false,
                    labels: {
                        color: "#ccc",
                        font: {
                            family: "Inter",
                            size: 15
                        }
                    }
                },

                tooltip: {
                    backgroundColor: "#111",
                    titleColor: "#fff",
                    bodyColor: "#ddd",
                    borderColor: ORANGE,
                    borderWidth: 1,
                    callbacks: {
                        label: item => {
                            const axis = item.dataset.yAxisID === "y2" ? (extra.y2.suffix || "") : suffix;
                            return `${item.dataset.label}: ${formatNumber(item.raw)}${axis}`;
                        }
                    }
                }
            },

            scales: scales
        }
    });
}

// 500000-> 500,000
function formatNumber(value) {
    return Number(value).toLocaleString("en-CA", { maximumFractionDigits: 2 });
}

// 17 -> 5 PM
function formatHour(hour) {
    const h = Number(hour);
    return `${h % 12 === 0 ? 12 : h % 12} ${h < 12 ? "AM" : "PM"}`;
}

// 15 -> 3 PM to 6 PM
function formatHourRange(start, hours = 3) {
    return `${formatHour(start)} to ${formatHour((start + hours) % 24)}`;
}

function setText(id, text) {
    const el = document.getElementById(id);
    if (el) el.innerText = text;
}

function setHTML(id, html) {
    const el = document.getElementById(id);
    if (el) el.innerHTML = html;
}

// helper function to fetch data from the API
async function getData(endpoint) {
    const response = await fetch(`${BASE_URL}/${endpoint}`);
    return response.json();
}
