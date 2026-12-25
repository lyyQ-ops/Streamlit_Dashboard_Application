chart = (
    alt.Chart(df)
    .transform_fold(
        [
            "Expensed Equipment",
            "Supplies",
            "Computer Services",
            "Equipment Maintenance",
            "Building Maintenance",
            "Utilities",
        ],
        as_=["Category", "Value"],
    )
    .mark_area()
    .encode(
        x=alt.X("Year:O", title="Year"),
        y=alt.Y("sum(Value):Q", stack="zero", title="Total Value"),
        color=alt.Color("Category:N", title="Category"),
        tooltip=[
            alt.Tooltip("Year:O", title="Year"),
            alt.Tooltip("Category:N", title="Category"),
            alt.Tooltip("sum(Value):Q", title="Total Value"),
        ],
    )
)
chart = chart.properties(title="Build and Supply Expenses by Year")
chart = chart.properties(title="Build and Supply Expenses by Year")
chart = chart.properties(title="Building and Supply Expenses by Year")