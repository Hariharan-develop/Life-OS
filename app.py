import streamlit as st
import pandas as pd
import os, time, urllib.parse
from dotenv import load_dotenv
from google import genai

st.set_page_config(page_title="Life-OS Dashboard", layout="wide")
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    load_dotenv()
    API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api) if api else None

st.title("Life-OS Wellbeing Dashboard")
st.caption("Track your screen time and get AI advice.")

@st.cache_data
def load_data():
    df = pd.read_csv("screentime.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

try:
    df = load_data()
except:
    st.error("screentime.csv not found")
    st.stop()

with st.sidebar:
    st.header("Dashboard")
    day = st.selectbox("Select Date", sorted(df["Date"].dt.date.unique())[::-1])
    goal = st.slider("Daily Goal", 60, 600, 240)

today = df[df["Date"].dt.date == day]
total = today["Minutes_Used"].sum()
top = today.groupby("App_Name")["Minutes_Used"].sum().idxmax() if len(today) else "No Data"
diff = total - goal

c1, c2, c3 = st.columns(3)
c1.metric("Screen Time", f"{total//60}h {total%60}m")
c2.metric("Top App", top)
c3.metric("Goal", f"{diff} min", diff, delta_color="inverse")

l, r = st.columns(2)
l.subheader("Today's Activity")
l.dataframe(today, use_container_width=True, hide_index=True)

summary = today.groupby("Category")["Minutes_Used"].sum()
r.subheader("Category Summary")
r.dataframe(summary.reset_index(), use_container_width=True, hide_index=True)

st.divider()

st.subheader("14-Day Screen Time Trend")
trend = df.groupby("Date")["Minutes_Used"].sum()
st.line_chart(trend)

st.subheader("Category Usage")
st.bar_chart(summary)

with st.expander("Health Tips"):
    st.write("Take breaks every hour.")
    st.write("Walk for 20 minutes daily.")
    st.write("Drink enough water.")
    st.write("Read books instead of scrolling.")

st.subheader("Daily Reflection")

with st.form("form1"):
    mood = st.selectbox("Mood",["Happy", "Normal", "Tired", "Stressed"])
    note = st.text_area("Why was your screen time high?")
    submit = st.form_submit_button("Save")

if submit:
    st.success("Reflection Saved")
st.subheader("Activity Planner")
plan = pd.DataFrame({
    "Task":["Exercise","Reading","Meditation"],
    "Status":["Pending","Pending","Pending"],
    "Minutes":[30,20,15]
})

edit = st.data_editor(
    plan,
    use_container_width=True
)

if st.button("Save Planner"):
    st.success("Planner Updated")
    st.dataframe(edit)

analyze = st.button("Analyze My Lifestyle")

if analyze:
    with st.spinner("Analyzing..."):
        time.sleep(2)

    st.toast("Analysis Complete")
    if analyze:
        st.subheader("AI Coach")
    if client:
        data = summary.to_string()
        prompt = f"""You are a productivity coach.Today's screen time: {data} Give simple advice. Tell which category is high. Suggest offline activities like walking, reading, exercise and meditation. Keep the answer under 150 words."""
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            if total <= 180:
                st.info(response.text)
            elif total <= 300:
                st.warning(response.text)
            else:
                st.error(response.text)

        except Exception as e:
            st.error(e)

    else:
        st.error("Gemini API Key not found")

    st.subheader("Daily Avatar")

    if total > 360:
        avatar = "a tired zombie using a mobile phone"
    elif total > 240:
        avatar = "a distracted student with many notifications"
    else:
        avatar = "a focused student studying and exercising"

    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(avatar)

    st.image(url, caption="Productivity Avatar", use_container_width=True)

st.divider()
st.caption("Life-OS Dashboard | Streamlit | Gemini AI")