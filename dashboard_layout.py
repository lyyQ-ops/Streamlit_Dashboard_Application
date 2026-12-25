import streamlit as st

# Top: Profit by Year
st.altair_chart(chart_2, use_container_width=True)

# Middle: Revenue and Payroll next to Taxes by Country
col1, col2 = st.columns(2)
with col1:
    st.altair_chart(chart_3, use_container_width=True)
with col2:
    st.altair_chart(chart_4, use_container_width=True)

# Bottom: Expenses by Year
st.altair_chart(chart_1, use_container_width=True)