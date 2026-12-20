// time analysis kpis
getData("peak-hour")
    .then(data => {
        setText("peakHourCard", `${data}:00`);
    });

getData("most-dangerous-day")
    .then(data => {
        setText("mostDangerousDayCard", data);
    });

getData("most-dangerous-month")
    .then(data => {
        setText("mostDangerousMonthCard", data);
    });

getData("rush-hour-share")
    .then(data => {
        setText("rushHourShareCard", `${data.rush_hour_share}%`);
    });


// time analysis charts
getData("hourly")     // calls flask
    .then(data => { //json -> js object
        const chartData = {
            labels: Object.keys(data).map(formatHour),
            values: Object.values(data)
        };
        createChart("hourChart", "Accidents by Hour", chartData, "line");
    });

getData("daily")
    .then(data => {
        createChart("dayChart", "Accidents by Day", data, "line");
    });

getData("hourly-by-day-type")
    .then(data => {
        createChart("dayTypeChart", "", { labels: data.labels.map(formatHour) }, "line", {
            datasets: [
                { label: "Average Weekday", data: data.weekday, color: ORANGE },
                { label: "Average Weekend Day", data: data.weekend, color: BLUE }
            ],
            zero: true
        });
    });

getData("rush-vs-non-rush")
    .then(data => {
        createChart("rushChart", "Accidents per Hour", data, "bar", {
            color: [ORANGE, GREY]
        });

        const times = (data.values[0] / data.values[1]).toFixed(1);
        setHTML("noteRush",
            `Rush hours (7-10 AM and 4-7 PM) average <b>${data.values[0]}</b> accidents per hour, ` +
            `<b>${times}x</b> the rate of the rest of the day (${data.values[1]}).`);
    });

getData("monthly")
    .then(data => {
        createChart("monthChart", "Average Accidents per Month", data, "line");
    });

getData("accidents-monthly")
    .then(data => {
        createChart("timelineChart", "Accidents per Month", data, "line", { small: true, zero: true });
    });


// notes under the charts
getData("time-summary")
    .then(data => {
        setText("peakHourSub",
            `Most accidents occur at ${formatHour(data.peak_hour)} (${data.peak_hour_share}% of the total)`);

        setHTML("notePeak",
            `Peak hours are <b>${formatHourRange(data.window_start)}</b>. Those three hours hold <b>${data.window_share}%</b> of all accidents, ` +
            `with ${formatHour(data.peak_hour)} the single busiest hour and ${formatHour(data.quietest_hour)} the quietest.`);

        setHTML("noteWeek",
            `Weekdays average <b>${data.weekday_avg}</b> accidents a day against <b>${data.weekend_avg}</b> on weekends. ` +
            `${data.busiest_day} has ${data.busiest_vs_quietest_day_pct}% more than ${data.quietest_day}. ` +
            `Weekends have no morning peak, but more accidents after midnight.`);

        setHTML("noteMonth",
            `<b>${data.busiest_month}</b> is the worst month (about ${formatNumber(data.busiest_month_avg)} accidents) ` +
            `and <b>${data.quietest_month}</b> the calmest (about ${formatNumber(data.quietest_month_avg)}). ` +
            `Fall and early winter run higher than spring.`);
    });
