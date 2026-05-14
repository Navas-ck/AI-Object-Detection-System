import streamlit as st
import requests
import json
import websocket
import threading
import time

from streamlit.runtime.scriptrunner import add_script_run_ctx

# --- CONFIG ---
API_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/stream_response"

st.set_page_config(page_title="AI Product Verifier", layout="wide")

st.title("🧠 AI Product Verification Service")
st.markdown("Upload a product image and details to verify authenticity.")

# -------- SIDEBAR --------
st.sidebar.header("Product Details")

product_name = st.sidebar.text_input(
    "Product Name",
    key="product_name"
)

purchased_date = st.sidebar.date_input("Purchased Date")

warranty = st.sidebar.text_input(
    "Warranty Info",
    key="warranty"
)

# ⭐ Color guidance for users
st.sidebar.caption(
    "Tip: [What the product is] + [Key physical features] + [Primary use]"


    "(e.g: A smartphone with a touchscreen display and camera used for communication and mobile applications."
)

description = st.sidebar.text_area(
    "Product Description",
    key="description"
)

# --- MAIN AREA: Image Upload ---
uploaded_file = st.file_uploader("Upload Product Image", type=["jpg", "png", "jpeg"])

if "messages" not in st.session_state:
    st.session_state.messages = []

if "verification_result" not in st.session_state:
    st.session_state.verification_result = None

if "is_verifying" not in st.session_state:
    st.session_state.is_verifying = False

# --- WEBSOCKET HANDLER ---
def on_message(ws, message):
    data = json.loads(message)
    st.session_state.messages.append(data)
    # If completed, store result
    if data.get("status") == "completed":
        st.session_state.verification_result = data.get("result")
    elif data.get("status") == "failed":
         st.session_state.verification_result = {"error": data.get("message")}

def on_error(ws, error):
    st.session_state.messages.append({"status": "error", "message": str(error)})

def on_close(ws, close_status_code, close_msg):
    st.session_state.messages.append({"status": "info", "message": "Connection closed"})

def start_ws(request_id):
    ws_endpoint = f"{WS_URL}/{request_id}"
    ws = websocket.WebSocketApp(ws_endpoint,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    ws.run_forever()

# --- VERIFY BUTTON ---
if st.button("Verify Product"):
    if uploaded_file is None:
        st.error("Please upload an image.")
    else:
        st.session_state.messages = [] # Clear previous messages
        st.session_state.verification_result = None
        
        # Prepare Request
        product_info = {
            "productName": product_name,
            "purchasedDate": str(purchased_date),
            "warranty": warranty,
            "description": description
        }
        
        files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
        data = {"productInfo": json.dumps(product_info)}
        
        with st.spinner("Uploading and starting verification..."):
            try:
                response = requests.post(f"{API_URL}/verify_product", files=files, data=data)
                if response.status_code == 200:
                    resp_json = response.json()
                    req_id = resp_json["requestIdentifier"]
                    st.success(f"Verification started! ID: {req_id}")
                    
                    # Start WebSocket in a separate thread to listen for updates
                    # Note: In Streamlit, threads can be tricky with session state update.
                    # We will use a placeholder to update UI or rerun.
                    # Actually, for a simple demo, we can just poll the backend or use a simple loop if WS is hard to integrate with sync Streamlit.
                    # But the requirement is WS.
                    # Standard `websocket-client` blocks. We run it in thread. 
                    # But updating st.session_state from thread works, but we need to trigger a rerun to see changes? 
                    # Use st.fragment or st.empty if possible, or just auto-refresh.
                    
                    st.session_state.is_verifying = True
                    t = threading.Thread(target=start_ws, args=(req_id,))
                    add_script_run_ctx(t)
                    t.start()
                    
                    # Force a rerun to enter the polling loop
                    st.rerun()
                    
                else:
                    st.error(f"Failed to start verification: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")

# --- POLLING LOOP ---
if st.session_state.is_verifying:
    if st.session_state.verification_result:
        # If we have a result, stop verifying
        st.session_state.is_verifying = False
        st.rerun()
    else:
        # Still verifying, wait and rerun
        time.sleep(1)
        st.rerun()

# --- DISPLAY STATUS & RESULT ---
st.subheader("Real-time Status")
status_container = st.container(height=300)

# We need a way to refresh the page to show new messages from the thread
# Logic moved to polling loop above

with status_container:
    for msg in st.session_state.messages:
        status = msg.get("status")
        text = msg.get("message")
        if status == "processing":
            st.info(f"⚙️ {text}")
        elif status == "thinking":
            st.warning(f"🧠 {text}")
        elif status == "completed":
            st.success("✅ Verification Complete")
        elif status == "failed":
            st.error(f"❌ {text}")
        else:
            st.write(f"ℹ️ {text}")

if st.session_state.verification_result:
    st.divider()
    st.subheader("Final Verification Result")
    res = st.session_state.verification_result
    
    if "error" in res:
        st.error(res["error"])
    else:
        matched = res.get("matchedStatus")
        desc = res.get("description")
        
        if matched:
            st.success("## ✅ MATCH CONFIRMED")
        else:
            st.error("## ❌ NO MATCH DETECTED")
        
        st.markdown(f"**Reasoning:** {desc}")
        # Display exactly as requested: "result": { ... }
        st.json({"result": res})

