chart = alt.layer(
    alt.Chart(df)
    .transform_aggregate(total_revenue="sum(Revenue)", groupby=["Hotel ID"])
    .mark_bar(color="blue", opacity=0.7)
    .encode(
        x=alt.X("Hotel ID:N"),
        y=alt.Y("total_revenue:Q", title="Revenue and Annual payroll")
    ),
    alt.Chart(df)
    .transform_aggregate(total_payroll="sum(Annual payroll)", groupby=["Hotel ID"])
    .mark_bar(color="red", opacity=0.7)
    .encode(
        x=alt.X("Hotel ID:N"),
        y=alt.Y("total_payroll:Q", title="Revenue and Annual payroll")
    )
)
chart = chart.properties(
    title="Revenue and Annual payroll"
)