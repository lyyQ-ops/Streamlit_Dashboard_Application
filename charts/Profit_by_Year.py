chart = alt.Chart(df).mark_line(point=True).encode(
    x=alt.X("Year:O", title="Year"),
    y=alt.Y("sum(Profit):Q", title="Total Profit"),
    tooltip=[alt.Tooltip("Year:O"), alt.Tooltip("sum(Profit):Q", title="Total Profit")]
).properties(
    title="Profit by Year"
)
chart = chart.encode(
    y=alt.Y(
        "Total profit",
        type="quantitative",
        scale=alt.Scale(domain=[18000000, 22000000])
    )
)
chart = chart.encode(
    y=alt.Y("sum(Profit):Q", scale=alt.Scale(domain=[18000000, 22000000]))
)
chart = chart.encode(
    y=alt.Y("sum(Profit)", scale=alt.Scale(domain=[19000000, 21000000]))
)