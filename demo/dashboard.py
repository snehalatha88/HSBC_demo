import streamlit as st
#sneha is good girl
import pandas as pd
import altair as alt
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(page_title="Fraud Monitoring Dashboard", layout="wide")
st.title("🚨 Enterprise Fraud & AML Monitoring System")

file_path = "transactions.csv"

# --------------------------------------------------
# AUTO REFRESH (Every 3 seconds)
# --------------------------------------------------
st_autorefresh(interval=3000, key="live_refresh")

# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------
if "frozen_tx" not in st.session_state:
    st.session_state.frozen_tx = []

if "alert_sent" not in st.session_state:
    st.session_state.alert_sent = []

if "investigation_cases" not in st.session_state:
    st.session_state.investigation_cases = []

# --------------------------------------------------
# LOAD TRANSACTION DATA
# --------------------------------------------------
df = pd.read_csv(file_path)

if df.empty:
    st.warning("No transaction data available.")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")

df["risk_category"] = df["risk_score"].apply(
    lambda x: "Fraud" if x > 0.7 else "Valid"
)

df["verification"] = df["risk_score"].apply(
    lambda x: "Confirmed Fraud" if x > 0.7 else "Verified"
)

# --------------------------------------------------
# LAYOUT
# --------------------------------------------------
row1_col1, row1_col2, row1_col3 = st.columns(3)
row2_col1, row2_col2 = st.columns([2, 1])

# ==================================================
# ROW 1 — METRICS
# ==================================================
with row1_col1:
    total_tx = len(df)
    fraud_tx = len(df[df["risk_score"] > 0.7])
    frozen_tx_count = len(st.session_state.frozen_tx)

    st.metric("Total Transactions", total_tx)
    st.metric("Unusual Transactions", fraud_tx)
    st.metric("Frozen Transactions", frozen_tx_count)

# ==================================================
# ROW 1 — LIVE TIME SERIES CHART
# ==================================================
with row1_col2:

    latest_time = df["timestamp"].max()
    window_start = latest_time - pd.Timedelta(minutes=2)

    live_df = df[df["timestamp"] >= window_start].copy()
    live_df["time_sec"] = live_df["timestamp"].dt.strftime("%H:%M:%S")

    chart_data = (
        live_df.groupby(["time_sec", "risk_category"])
        .size()
        .reset_index(name="count")
    )

    line_chart = (
        alt.Chart(chart_data)
        .mark_line(interpolate="monotone")
        .encode(
            x=alt.X("time_sec:N", title="Live Time"),
            y=alt.Y("count:Q", title="Transactions"),
            color="risk_category:N",
            tooltip=["time_sec", "risk_category", "count"],
        )
        .properties(height=280, title="📈 Live Transactions (Last 5 Minutes)")
    )

    st.altair_chart(line_chart, use_container_width=True)

# ==================================================
# ROW 1 — DONUT CHART
# ==================================================
with row1_col3:

    verification_data = df["verification"].value_counts().reset_index()
    verification_data.columns = ["status", "count"]

    donut_chart = (
        alt.Chart(verification_data)
        .mark_arc(innerRadius=70)
        .encode(
            theta="count:Q",
            color="status:N",
            tooltip=["status", "count"],
        )
        .properties(height=280, title="Verification Status")
    )

    st.altair_chart(donut_chart, use_container_width=True)

# ==================================================
# ROW 2 — UNUSUAL TRANSACTION ALERTS
# ==================================================
with row2_col1:
    st.subheader("🚨 High-Risk Transaction Alerts")

    alerts_df = (
        df[df["risk_score"] > 0.7]
        .sort_values(by="risk_score", ascending=False)
        .head(5)
    )

    if alerts_df.empty:
        st.success("No unusual transactions detected.")
    else:
        for _, row in alerts_df.iterrows():

            tx_id = row["transaction_id"]

            with st.expander(
                f"Client {row['sender_name']} transferred "
                f"${row['amount']:.2f} to "
                f"{row['receiver_name']} ({row['location']})"
            ):

                st.write(f"**Transaction ID:** {tx_id}")
                st.write(f"**Risk Score:** {row['risk_score']:.2f}")
                st.write(f"**Timestamp:** {row['timestamp']}")

                col1, col2 = st.columns(2)

                # FREEZE TRANSACTION
                if tx_id not in st.session_state.frozen_tx:
                    if col1.button("🛑 Freeze Transaction", key=f"freeze_{tx_id}"):

                        st.session_state.frozen_tx.append(tx_id)

                        # Create Investigation Case
                        st.session_state.investigation_cases.append({
                            "Transaction ID": tx_id,
                            "Client": row["sender_name"],
                            "Amount": f"${row['amount']:.2f}",
                            "Assigned To": "Agent Smith"
                                if len(st.session_state.investigation_cases) % 2 == 0
                                else "Agent Lee",
                            "Status": "Investigation Opened",
                            "Last Updated": datetime.now().strftime("%H:%M:%S")
                        })

                        st.success("Transaction Frozen & Case Created")

                else:
                    col1.error("Transaction Already Frozen")

                # SEND ALERT
                if tx_id not in st.session_state.alert_sent:
                    if col2.button("📩 Send Alert to Customer", key=f"alert_{tx_id}"):

                        st.session_state.alert_sent.append(tx_id)
                        st.info("Alert message sent to customer's registered mobile.")
                else:
                    col2.success("Customer Alert Already Sent")

# ==================================================
# ROW 2 — REAL-TIME INVESTIGATION PANEL
# ==================================================
with row2_col2:
    st.subheader("🔍 Ongoing Investigation")

    # Simulate automatic case progress update
    for case in st.session_state.investigation_cases:

        if case["Status"] == "Investigation Opened":
            case["Status"] = "In Review"
        elif case["Status"] == "In Review":
            case["Status"] = "Confirmed Fraud"

        case["Last Updated"] = datetime.now().strftime("%H:%M:%S")

    if len(st.session_state.investigation_cases) == 0:
        st.info("No active investigations.")
    else:
        investigation_df = pd.DataFrame(st.session_state.investigation_cases)
        st.dataframe(investigation_df, use_container_width=True)

