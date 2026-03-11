import streamlit as st
import json
from pathlib import Path
import uuid

st.title("☕ Smart Coffee Kiosk Dashboard")

json_file = Path("inventory.json")

if json_file.exists():
    with open(json_file, "r") as f:
        inventory = json.load(f)
else:
    # Default data if file doesn't exist
    inventory = [] 

if "orders" not in st.session_state:
    st.session_state.orders = []

with open(json_file, "w") as f:
    json.dump(inventory, f, indent=4)

tab1, tab2, tab3, tab4 = st.tabs([
    "Place Order",
    "View Inventory",
    "Restock",
    "Manage Orders"
])

with tab1:
    st.header("Place Order")

    item_names = [item["name"] for item in inventory]

    selected_item = st.selectbox("Select Item", item_names,key="select_item_1")
    quantity = st.number_input("Quantity", min_value=1, step=1)
    customer = st.text_input("Customer Name")

    if st.button("Place Order"):

        for item in inventory:
            if item["name"] == selected_item:

                if item["stock"] >= quantity:

                    item["stock"] -= quantity
                    total = item["price"] * quantity

                    order = {
                        "order_id": str(uuid.uuid4())[:8],
                        "customer": customer,
                        "item": selected_item,
                        "quantity": quantity,
                        "total": total,
                        "status": "Placed"
                    }

                    st.session_state.orders.append(order)

                    with open(json_file, "w") as f:
                        json.dump(inventory, f, indent=4)

                    st.success("Order Placed!")

                    with st.expander("Receipt"):
                        st.write(order)

                else:
                    st.error("Out of Stock")

with tab2:
    st.header("Inventory")

    search = st.text_input("Search items")

    filtered_inventory = [
        item for item in inventory
        if search.lower() in item["name"].lower()
    ]

    total_stock = sum(item["stock"] for item in inventory)
    st.metric("Total Items in Stock", total_stock)

    for item in filtered_inventory:
        if item["stock"] < 10:
            st.warning(f"⚠️ {item['name']} - Only {item['stock']} left!")
        else:
            st.write(f"{item['name']} - Stock: {item['stock']}")

with tab3:
    st.header("Restock Items")

    item_names = [item["name"] for item in inventory]
    selected_item = st.selectbox("Select Item", item_names, key="select_item_2")

    restock_amount = st.number_input("Add Stock", min_value=1)

    if st.button("Restock"):

        for item in inventory:
            if item["name"] == selected_item:
                item["stock"] += restock_amount

        with open(json_file, "w") as f:
            json.dump(inventory, f, indent=4)

        st.success("Stock Updated!")

with tab4:
    st.header("Manage Orders")

    if len(st.session_state.orders) == 0:
        st.write("No orders yet.")

    else:
        order_ids = [order["order_id"] for order in st.session_state.orders]
        selected_order = st.selectbox("Select Order to Cancel", customer, key="select_order_3")

        if st.button("Cancel Order"):

            for order in st.session_state.orders:
                if order["customer"] == selected_order:

                    order["status"] = "Cancelled"

                    for item in inventory:
                        if item["name"] == order["item"]:
                            item["stock"] += order["quantity"]

            with open(json_file, "w") as f:
                json.dump(inventory, f, indent=4)

            st.success("Order Cancelled and Stock Refunded")