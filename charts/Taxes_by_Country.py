chart = alt.Chart(df).mark_bar().encode(
    x=alt.X("Country:N", sort="-y", title="Country"),
    y=alt.Y("sum(Taxes and license fees):Q", title="Total Taxes and License Fees"),
    color=alt.Color("Country:N", legend=None),
    tooltip=["Country:N", alt.Tooltip("sum(Taxes and license fees):Q", title="Total Taxes and License Fees")]
).properties(
    title="Total Taxes and License Fees by Country"
)
