import streamlit as st
from decimal import Decimal, ROUND_HALF_UP

# Configurable Business Rules
DISCOUNT_THRESHOLD = Decimal('2000.00')
DISCOUNT_RATE = Decimal('0.10')
GST_RATE = Decimal('0.18')

# Default Product List
DEFAULT_PRODUCTS = {
    "Milk (1L)": Decimal('55.00'),
    "Bread (1 loaf)": Decimal('40.00'),
    "Eggs (12 pcs)": Decimal('90.00'),
    "Rice (5kg)": Decimal('420.00'),
    "Sugar (1kg)": Decimal('45.00'),
    "Oil (1L)": Decimal('170.00'),
    "Soap (pack)": Decimal('120.00'),
    "Notebook": Decimal('60.00'),
    "Pen (pack)": Decimal('35.00'),
    "Chocolate": Decimal('150.00'),
}

# Helper to format currency
def money(v: Decimal) -> str:
    return f"₹{v.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}"

# Billing calculation
def calculate_bill(cart, products):
    subtotal = Decimal('0.00')
    line_items = []
    for name, qty in cart.items():
        price = products.get(name, Decimal('0.00'))
        qty = int(qty)
        line_total = price * qty
        subtotal += line_total
        line_items.append({"name": name, "price": price, "qty": qty, "line_total": line_total})

    discount = Decimal('0.00')
    if subtotal >= DISCOUNT_THRESHOLD:
        discount = (subtotal * DISCOUNT_RATE).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    taxable = (subtotal - discount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    gst_amount = (taxable * GST_RATE).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    total = (taxable + gst_amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return {
        "line_items": line_items,
        "subtotal": subtotal,
        "discount": discount,
        "taxable": taxable,
        "gst_amount": gst_amount,
        "total": total
    }

# Initialize session states
if 'cart' not in st.session_state:
    st.session_state.cart = {}
if 'products' not in st.session_state:
    st.session_state.products = DEFAULT_PRODUCTS.copy()

# Sidebar navigation
page = st.sidebar.radio("Navigate", ["🏠 Home", "🛒 Cart", "✅ Checkout", "📦 Manage Products"])

st.title("🧾 Grocery Billing System")

# --------------------- HOME ---------------------
if page == "🏠 Home":
    st.header("🛍 Products")
    with st.form("add_form"):
        product = st.selectbox("Choose a product", list(st.session_state.products.keys()))
        quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
        submitted = st.form_submit_button("Add to Cart")
        if submitted:
            cart = st.session_state.cart
            cart[product] = cart.get(product, 0) + quantity
            st.success(f"Added {quantity} × {product} to cart.")

    st.markdown("### 🧾 Price List")
    for name, price in st.session_state.products.items():
        st.write(f"- {name}: {money(price)}")

# --------------------- CART ---------------------
elif page == "🛒 Cart":
    st.header("🛒 Your Cart")
    cart = st.session_state.cart

    if not cart:
        st.info("Your cart is empty.")
    else:
        update_form = st.form("update_cart")
        updated_cart = {}
        for product, qty in cart.items():
            new_qty = update_form.number_input(f"{product}", min_value=0, value=qty, step=1, key=product)
            if new_qty > 0:
                updated_cart[product] = new_qty
        update_submitted = update_form.form_submit_button("Update Cart")
        if update_submitted:
            st.session_state.cart = updated_cart
            st.success("Cart updated.")

        # Remove buttons
        for product in list(cart):
            if st.button(f"Remove {product}"):
                st.session_state.cart.pop(product)
                st.experimental_rerun()

        # Bill
        bill = calculate_bill(cart, st.session_state.products)
        st.markdown("### 🧾 Bill Summary")
        for item in bill["line_items"]:
            st.write(f"- {item['qty']} × {item['name']} @ {money(item['price'])} = {money(item['line_total'])}")

        st.write(f"*Subtotal:* {money(bill['subtotal'])}")
        if bill['discount'] > 0:
            st.write(f"*Discount (10%):* -{money(bill['discount'])}")
        st.write(f"*Taxable Amount:* {money(bill['taxable'])}")
        st.write(f"*GST (18%):* {money(bill['gst_amount'])}")
        st.write(f"### 💰 Total: {money(bill['total'])}")

# --------------------- CHECKOUT ---------------------
elif page == "✅ Checkout":
    cart = st.session_state.cart
    if not cart:
        st.warning("Your cart is empty.")
    else:
        bill = calculate_bill(cart, st.session_state.products)
        st.markdown("### ✅ Final Bill")
        for item in bill["line_items"]:
            st.write(f"- {item['qty']} × {item['name']} @ {money(item['price'])} = {money(item['line_total'])}")

        st.write(f"*Subtotal:* {money(bill['subtotal'])}")
        if bill['discount'] > 0:
            st.write(f"*Discount (10%):* -{money(bill['discount'])}")
        st.write(f"*Taxable Amount:* {money(bill['taxable'])}")
        st.write(f"*GST (18%):* {money(bill['gst_amount'])}")
        st.write(f"### 💰 Total: {money(bill['total'])}")

        if st.button("Confirm & Checkout"):
            st.success("🎉 Checkout successful!")
            st.session_state.cart = {}  # Clear cart

# --------------------- MANAGE PRODUCTS ---------------------
elif page == "📦 Manage Products":
    st.header("📦 Check, Update & Add Products")

    st.markdown("### 🧾 Current Product List")
    st.write("Modify prices or add new products below:")

    # --- Update existing products ---
    with st.form("update_products_form"):
        updated_products = {}
        for name, price in st.session_state.products.items():
            new_price = st.number_input(
                f"{name} Price (₹)",
                min_value=1.0,
                value=float(price),
                step=1.0,
                key=f"price_{name}"
            )
            updated_products[name] = Decimal(str(new_price))

        update_products_btn = st.form_submit_button("✅ Update Products")
        if update_products_btn:
            st.session_state.products.update(updated_products)
            st.success("✅ Product prices updated successfully!")

    # --- Add new product ---
    st.markdown("### ➕ Add New Product")
    with st.form("add_new_product_form"):
        new_name = st.text_input("Product Name")
        new_price = st.number_input("Product Price (₹)", min_value=1.0, value=1.0, step=1.0)
        add_product_btn = st.form_submit_button("➕ Add Product")
        if add_product_btn:
            if new_name.strip() == "":
                st.error("Product name cannot be empty!")
            elif new_name in st.session_state.products:
                st.warning("Product already exists!")
            else:
                st.session_state.products[new_name] = Decimal(str(new_price))
                st.success(f"✅ {new_name} added successfully!")
                st.experimental_rerun()

    # Show updated product list
    st.markdown("### 🧾 Updated Product List")
    for name, price in st.session_state.products.items():
        st.write(f"- {name}: ₹{price}")