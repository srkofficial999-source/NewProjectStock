import streamlit as st, requests, os, time, json
st.set_page_config(page_title="AI Trader Eye", layout="centered")
BACKEND = os.environ.get("BACKEND_URL","http://localhost:8000")
API_KEY = os.environ.get("ADMIN_API_KEY","secret")

st.title("AI Trader Eye — Live (Mobile)")

def get_top():
    try:
        r = requests.get(BACKEND + "/top_signals", timeout=3)
        return r.json()
    except:
        return {"buys":[],"sells":[],"ts":None}

while True:
    data = get_top()
    st.subheader(f"Updated: {data.get('ts')}")
    cols = st.columns(2)
    with cols[0]:
        st.markdown("### 🔥 Top BUY")
        for s in data.get('buys',[]):
            st.markdown(f"**{s['symbol']}**  —  {s['price']:.2f}  |  Conf: {int(s['confidence']*100)}%")
            st.write(f"RSI {int(s['rsi'])}  •  Vol {int(s['vol'])}")
            if st.button(f"Confirm BUY {s['symbol']}", key="buy_"+s['symbol']):
                payload = {"signal_id": f"{s['symbol']}_{int(time.time())}", "symbol": s['symbol'], "side":"BUY", "qty":1, "price":s['price']}
                h = {"x-api-key": API_KEY}
                resp = requests.post(BACKEND + "/execute_confirm", json=payload, headers=h)
                if resp.ok: st.success("Order queued ✅")
                else: st.error("Failed to queue ❌")
    with cols[1]:
        st.markdown("### 🔻 Top SELL")
        for s in data.get('sells',[]):
            st.markdown(f"**{s['symbol']}**  —  {s['price']:.2f}  |  Conf: {int(s['confidence']*100)}%")
            st.write(f"RSI {int(s['rsi'])}  •  Vol {int(s['vol'])}")
            if st.button(f"Confirm SELL {s['symbol']}", key="sell_"+s['symbol']):
                payload = {"signal_id": f"{s['symbol']}_{int(time.time())}", "symbol": s['symbol'], "side":"SELL", "qty":1, "price":s['price']}
                h = {"x-api-key": API_KEY}
                resp = requests.post(BACKEND + "/execute_confirm", json=payload, headers=h)
                if resp.ok: st.success("Order queued ✅")
                else: st.error("Failed to queue ❌")
    time.sleep(3)
