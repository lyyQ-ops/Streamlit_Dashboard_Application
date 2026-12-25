#Build with AI-Powered Dashboards with Streamlit
#Refine and Maintain Your AI-powered Dashboard

#Import packages
import streamlit as st
import pandas as pd
import os,pickle
from openai import OpenAI
import numpy as np
import altair as alt
import logging
import traceback

#Enable Altair VegaFusion data transformer for efficient chart rendering
alt.data_transformers.enable("vegafusion")

#Gather API key
my_api_key = os.getenv("DEEPSEEK_API_KEY")

'''#Open file with API key
with open("streamlit project key.txt") as f:
    api_key = f.read().strip()'''

#Initialize OpenAI client with your API key
client = OpenAI(api_key=my_api_key,
                base_url="https://api.deepseek.com")

#Configure page
st.set_page_config(page_title="Hotel Dashboard", layout="wide")

#Wrte title
st.title("Interactive Hotel Dashboard")

#Setup log file for dashboard events, deeback, and errors
logging.basicConfig(
    filename="dashboard_maintenance.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
#Check for cleaned dataset, stop if missing
if not os.path.exists("cleaned_data_final.pkl"):
    st.error("No cleaned dataset found. Please complete previous lessons first.")
    st.stop()

#Load cleaned datset from pickle file
with open("cleaned_data_final.pkl", "rb") as f:
    df_full = pickle.load(f)

#Copy ful dataset for filtering
df = df_full.copy()

#Create sidbar for dynamic filter
st.sidebar.header("Choose Filters to Display")

#Identify numeric and categorical columns
numeric_cols = df_full.select_dtypes(include="number").columns.tolist()
cat_cols = df_full.select_dtypes(exclude="number").columns.tolist()

#User multiselects to choose which numeric and categorical columns to show as filters
selected_numeric = st.sidebar.multiselect("Numeric Filters", options=numeric_cols, default=[])
selected_cat = st.sidebar.multiselect("Categorical Filters", options=cat_cols, default=[])

#Create sliders for selected numeric columns
for col in selected_numeric:
    #Determine minimum and maximum values for the current numeric column
    min_val, max_val = float(df_full[col].min()), float(df_full[col].max())
    #Add a slider to the sidebar for selecting a numeric value range
    sel_range = st.sidebar.slider(
        #Label for the slider
        f"{col} Range",
        #Minimum possible value
        min_value=min_val,
        #Maximum possible value
        max_value=max_val,
        #Default slider range(full span)
        value=(min_val, max_val),
        #Unique key for this filter to track state
        key=f"filter_{col}"
    )
    #filter the dataset based on the selected slider range values
    df = df[(df[col] >= sel_range[0]) & (df[col] <= sel_range[1])]

#Create multiselects for selected categorical columns
for col in selected_cat:
    #Retreive sorted list of unique non-null options for the current categorical column
    options = sorted(df_full[col].dropna().unique().tolist())
    #Add a multiselect widget to the sidebar for selecting categories
    sel_opts = st.sidebar.multiselect(
        #Label for the nultiselect
        f"{col} Options",
        #Available selection options
        options=options,
        #default selection (select all by default)
        default=options,
        #Unique key for this filter to track state
        key=f"filter_{col}"
    )
    #filter the dataset based on the selected categories
    df = df[df[col].isin(sel_opts)]

#Log applies filters
logging.info(f"Filters applied - NUmeric: {selected_numeric}, Categorical: {selected_cat}")

#Check for existing saved dashboard layout
if not os.path.exists("dashboard_layout.py"):
    st.error("No dashboard layout found. Please complete the previous lesson first.")
    st.stop()

#Read in AI-generated layout code from file
with open("dashboard_layout.py", "r", encoding="utf-8") as f:
    dashboard_layout_code = f.read()

#Create directory to store chart files if it doesn't already exist
CHART_DIR = "charts"
os.makedirs(CHART_DIR, exist_ok=True)

#Initialize dictionary for charts
charts = {}

#Loop through each file in the cahrt directory, sorted alphabetically
for fname in sorted(os.listdir(CHART_DIR)):
    #Check if the file is a Python file by confirming it ends with ".py"
    if fname.lower().endswith(".py"):
        #Open the chart Python file and read its code as a string
        with open(os.path.join(CHART_DIR, fname), encoding="utf-8") as f:
            code = f.read()

        #Create a local namespce with required objects for chart code execution
        local_vars = {"df":df, "alt":alt}
        
        #Try to safely execute the chart code
        try:
            #Execute the code i an isolated local_vars context
            exec(code, {}, local_vars)
        
            #If a variable named 'chart' was created during code execution, store it in the chart dictionary
            if "chart" in local_vars:
                #Use the file name (without extension) as the chart's dictionary key
                chart_key = os.path.splitext(fname)[0]
                #Add the chart object to the charts dictionary
                charts[chart_key] = local_vars["chart"]
        
        #If any error occurs while loading a chart file, display and log an error message
        except Exception as e:
            st.error(f"Failed to load {fname}: {e}")

#Provide warning if no charts found in directory
if not charts:
    #Displa Streamlit warning message if no chart sare loaded into the dashboard
    st.warning("No saved charts found. Please generate charts first.")
    #Log this warning event to the log file
    logging.warning("No saved charts found when dashboard ran.")
    #Stop the app execution since ther's nothing to display
    st.stop()

#Display charts in the arrangement specified by saved dashboard layout code
try:
    #Map each chart to chart_1, chart_2, ... in the same sorted file order
    #used by the dashboard layout generator.
    chart_aliases = {
        f"chart_{index}": chart
        for index, chart in enumerate(charts.values(), start=1)
    }

    #Execute the AI-generated dashboard layout code, injecting charts and Streamlit into its local namespace
    exec(dashboard_layout_code, {}, charts | chart_aliases | {"st":st})
    #Log a success message if the dashboard layout executes without errors
    logging.info("Dashboard layout successfully executed.")
except Exception as e:
    #Display error message in the Streamlit UI if the layout execution fails
    st.error(f"Error running dashboard layout: {e}")
    #Log the error message to the log file
    logging.error(f"Error executing dashboard layout: {e}")
    #Log the full traceback for debugging purposes
    logging.error(traceback.format_exc())

#Add AI Chatbot section in sidebar
st.sidebar.header("AI Assistant")
#Determine if chat history exists in the seesion state and initiaize if it doesn't
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
#Create text field in sidebar to allow user to type in message
user_input = st.sidebar.text_input(
    "Ask a question about this hotel dashboard",
    key="ui_input"
)

#Check if send button is clicked
if st.sidebar.button("Send", key="ui_send"):
    if not user_input.strip():
        #Provide a warning if user has not entered any input
        st.sidebar.warning("Please enter a question before sending.")
        #Add user's message to chat history
    else:
        st.session_state.chat_history.append({"role":"user", "content":user_input})

        #build system prompt and add current chat history
        messages = [
            {
                "role":"system",
                "content":(
                    "You are an assistant helping analyze a hotel preformance dashboard."
                    "You have access to a filtered pandas DataFrame called 'df'. "
                    "For every question, return exactly one valid Python expression using only built-in functions "
                    "and pandas that answers the question from df. For example, use df.columns.tolist() for "
                    "column names or df.isna().sum().to_dict() for missing values. "
                    "Do not return code snippets, explanations, or markdown."
                )
            }
        ] + st.session_state.chat_history

        try:
            #Send chat history to OpenAI LLM and receive response
            resp = client.chat.completions.create(
                #Select model
                model="deepseek-flash",                
                #Define assistant's role and instructions                
                messages=messages                
            )
            #Extract and clean the expression returned by the assistant
            reply = resp.choices[0].message.content
            if not reply:
                raise ValueError("The assistant returned an empty response.")

            expression = reply.strip()
            if expression.startswith("```"):
                expression_lines = expression.splitlines()[1:]
                if expression_lines and expression_lines[-1].strip() == "```":
                    expression_lines = expression_lines[:-1]
                expression = "\n".join(expression_lines).strip()

            if not expression:
                raise ValueError("The assistant did not return a usable expression.")

            result = eval(expression, {"df":df, "pd":pd})
            if isinstance(result, pd.DataFrame):
                result = result.to_string(index=False)
            elif isinstance(result, pd.Series):
                result = result.to_string()
            elif isinstance(result, (list, tuple, set, pd.Index)):
                result = "、".join(str(item) for item in result)
            elif isinstance(result, dict):
                result = "；".join(f"{key}：{value}" for key, value in result.items())
            elif isinstance(result, (int, float, np.integer, np.floating)):
                result = f"{result:,}"

            st.session_state.chat_history.append({
                "role":"assistant",
                "content":f"Based on the current filters, the result is: {result}"
            })
        except Exception as e:
            #Handle API errors and add to chat history
            st.session_state.chat_history.append({
                "role":"assistant",
                "content":f"Error: {e}"
            })

#Loop through the chat history stored in session state and display each message
for msg in st.session_state.chat_history:
    if msg["role"] == "user":
        st.sidebar.markdown(f"**You:** {msg["content"]}")
    else:
            st.sidebar.markdown(f"**Bot:** {msg["content"]}")

#Add feedback section in the sidebar for user input
st.sidebar.header("Feedback")

#Create thumbs-up feedback button
if st.sidebar.button("👍 Dashboard looks great"):
    #Log positive feedback when user clicks thumbs-up
    logging.info("User feedback: 👍 Dashboard looks great")
    #Display thank you message in sidebar
    st.sidebar.success("Thank you for the positive feedback.")
#Create thumbs-down feedback button
if st.sidebar.button("👎 Needs improvement"):
    #Log negative feedback when user click thumbs-down
    logging.info("User feedback: 👎 Needs improvement")
    #Display thank you message or constructive feedback
    st.sidebar.info("Thanks, we'll review your feedback.")

#Add text input for written feedback
feedback = st.sidebar.text_area("Additional Comments")

#Save written feedback when submitted
if st.sidebar.button("Submitted Feedback"):
    #If text area is empty, prompt the user to enter feedback
    if not feedback.strip():
        st.sidebar.warning("Please enter your feedback before submitted.")
    else:
        #Log user's written feedback to log file
        logging.info(f"User written feedback: {feedback}")
        #Confirm feedback submission to user
        st.sidebar.success("Thank you, your feedback has been logged.")

#Read and display recent log entries for dashboard activity and feedback
with st.expander("Recent Log Entries"):

    #Read last 10 lines of the dashboard maintenance log
    if os.path.exists("dashboard_maintenance.log"):
        #Open the log file and read its content
        with open("dashboard_maintenance.log") as f:
            #Read only the last 10 lines for recent activity
            lines = f.readlines()[-10:]
        #Display last 10 log lines in a Streamlit code block
        st.code("".join(lines))
    else:
        #If log file doesn't exist yet, notify user
        st.write("No log entries found yet.")
