from flask import Flask, request, redirect, url_for, render_template_string, flash
from database import OrderDatabase
from decimal import Decimal

app = Flask(__name__)
app.secret_key = "order-manager-local-key"
db = OrderDatabase()

STATUSES = ["Pending", "Processing", "Shipped", "Delivered", "Cancelled"]

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Store Order Manager</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f4f7fb;color:#182230;font-family:Arial,sans-serif}
.sidebar{position:fixed;left:0;top:0;width:230px;height:100vh;background:#17243a;color:white;padding:28px 20px}
.logo{font-size:21px;font-weight:bold;margin-bottom:45px}
.logo span{color:#55a6ff}
.nav{padding:14px;background:#263853;border-radius:10px;color:#fff}
.main{margin-left:230px;padding:32px;max-width:1500px}
.top{display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap}
h1{margin:0;font-size:28px}
.subtitle{color:#7a8798;margin-top:8px}
.btn{background:#3478f6;color:white;border:0;padding:12px 18px;border-radius:9px;text-decoration:none;cursor:pointer;font-weight:bold}
.cards{display:grid;grid-template-columns:repeat(4,minmax(150px,1fr));gap:18px;margin:30px 0}
.card{background:white;border-radius:15px;padding:23px;box-shadow:0 3px 15px #17243a0a}
.card small{color:#7d8999;font-size:13px}
.metric{font-size:27px;font-weight:bold;margin-top:12px}
.panel{background:white;padding:24px;border-radius:15px;box-shadow:0 3px 15px #17243a0a;margin-bottom:25px}
.panelhead{display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap;margin-bottom:20px}
input,select{padding:11px 13px;border:1px solid #dce3ed;border-radius:8px;background:#fff;color:#182230}
table{width:100%;border-collapse:collapse}
th{text-align:left;color:#8792a2;font-size:12px;padding:15px 10px;border-bottom:1px solid #e8edf4}
td{padding:16px 10px;border-bottom:1px solid #eef1f6;font-size:14px}
.status{padding:6px 10px;border-radius:20px;font-size:12px;background:#edf2f8}
.Pending{color:#a46b00;background:#fff4d8}
.Processing{color:#2564c9;background:#e6f0ff}
.Shipped{color:#6746b5;background:#eee8ff}
.Delivered{color:#16834c;background:#e2f8ec}
.Cancelled{color:#b63b47;background:#ffe8eb}
.actions a{color:#3478f6;text-decoration:none;margin-right:10px}
.formgrid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.field label{display:block;font-size:13px;margin-bottom:8px;color:#687589}
.field input,.field select{width:100%}
.message{background:#e2f8ec;padding:12px;border-radius:8px;margin:15px 0}
@media(max-width:900px){.sidebar{width:65px;padding:20px 8px}.logo{font-size:0}.logo span{font-size:18px}.nav{font-size:0}.main{margin-left:65px;padding:18px}.cards{grid-template-columns:1fr 1fr}}
@media(max-width:550px){.cards{grid-template-columns:1fr 1fr}.formgrid{grid-template-columns:1fr}table{min-width:700px}.tablewrap{overflow-x:auto}.metric{font-size:22px}}

/* Professional responsive layout improvements */
.sidebar { background:#14233b; }
.sidebar .nav {
    color:#ffffff;
    font-weight:800;
    background:#30496b;
    border:1px solid #456187;
}
.sidebar p {
    color:#e0e9f6 !important;
    font-weight:700;
}
.logo { font-weight:800; letter-spacing:.4px; }
.main { min-width:0; }
.panel, .card { min-width:0; }
input { max-width:100%; }
@media(max-width:900px) {
    .sidebar {
        position:relative;
        width:100%;
        height:auto;
        padding:18px 20px;
    }
    .logo { font-size:21px; margin-bottom:15px; }
    .nav { display:inline-block; }
    .sidebar p { display:none; }
    .main { margin-left:0; padding:22px 18px; }
    .cards { grid-template-columns:repeat(2,minmax(0,1fr)); }
}
@media(max-width:550px) {
    .main { padding:16px 12px; }
    h1 { font-size:24px; }
    .cards { gap:10px; }
    .card { padding:16px; }
    .metric { font-size:22px; }
    .panel { padding:16px; }
    .panelhead form { width:100%; }
    .panelhead form input { width:65%; }
    .tablewrap { overflow-x:auto; }
    table { min-width:680px; }
}


@media(max-width:550px){
.tablewrap{overflow:visible!important}
table{min-width:0!important;width:100%!important}
thead{display:none}
tbody tr{
display:block;
background:#f9fbff;
border:1px solid #e3eaf4;
border-radius:12px;
padding:10px;
margin-bottom:15px;
}
tbody td{
display:flex;
justify-content:space-between;
align-items:flex-start;
gap:10px;
width:100%;
padding:10px 4px;
border-bottom:1px solid #e6edf5;
font-size:13px;
text-align:right;
overflow-wrap:anywhere;
}
tbody td:before{
font-weight:800;
color:#52647d;
text-align:left;
flex-shrink:0;
}
tbody td:nth-child(1):before{content:"ORDER ID"}
tbody td:nth-child(2):before{content:"CUSTOMER"}
tbody td:nth-child(3):before{content:"PRODUCT"}
tbody td:nth-child(4):before{content:"QUANTITY"}
tbody td:nth-child(5):before{content:"UNIT PRICE"}
tbody td:nth-child(6):before{content:"STATUS"}
tbody td:nth-child(7):before{content:"DATE"}
tbody td:nth-child(8):before{content:"ACTIONS"}
tbody td:last-child{border-bottom:0}
.panelhead form input{width:100%!important}
.panelhead form button{margin-top:8px}
}

</style>
</head>
<body>
<aside class="sidebar">
<div class="logo">STORE <span>MANAGER</span></div>
<div class="nav">▦ &nbsp; Dashboard & Orders</div>
<p style="color:#8291a7;font-size:12px;margin-top:40px">ORDER MANAGEMENT</p>
<p style="color:#b8c5d6">● &nbsp; All Orders</p>
<p style="color:#b8c5d6">● &nbsp; Sales Reports</p>
</aside>
<main class="main">
<div class="top">
<div><h1>Order Dashboard</h1><div class="subtitle">Manage your store orders and sales performance.</div></div>
<a class="btn" href="{{url_for('new_order')}}">＋ Create New Order</a>
</div>

<div class="cards">
<div class="card"><small>Total Orders</small><div class="metric">{{total}}</div></div>
<div class="card"><small>Pending Orders</small><div class="metric">{{pending}}</div></div>
<div class="card"><small>Today's Revenue</small><div class="metric">${{ '%.2f'|format(day.revenue) }}</div></div>
<div class="card"><small>Monthly Revenue</small><div class="metric">${{ '%.2f'|format(month.revenue) }}</div></div>
</div>

<div class="panel">
<div class="panelhead">
<div><h2 style="margin:0">Recent Orders</h2><div class="subtitle">View, search and manage your orders</div></div>
<form method="get">
<input name="search" placeholder="Search order number..." value="{{search}}">
<button class="btn">Search</button>
</form>
</div>
<div class="tablewrap">
<table>
<thead><tr><th>ORDER ID</th><th>CUSTOMER</th><th>PRODUCT</th><th>QTY</th><th>UNIT PRICE</th><th>STATUS</th><th>DATE</th><th>ACTIONS</th></tr></thead>
<tbody>
{% for o in orders %}
<tr>
<td><b>{{o.order_no}}</b></td><td>{{o.customer}}</td><td>{{o.product}}</td>
<td>{{o.quantity}}</td><td>${{ '%.2f'|format(o.unit_price_cents/100) }}</td>
<td><span class="status {{o.status}}">{{o.status}}</span></td><td>{{o.order_date}}</td>
<td class="actions"><a href="{{url_for('edit_order',oid=o.id)}}">Edit</a>
<a href="{{url_for('delete_order',oid=o.id)}}" onclick="return confirm('Delete this order?')">Delete</a></td>
</tr>
{% else %}
<tr><td colspan="8" style="text-align:center;padding:35px;color:#8792a2">No orders found.</td></tr>
{% endfor %}
</tbody></table>
</div>
</div>
<div class="panel">
<h2>Sales Overview</h2>
<p>Daily delivered sales: <b>${{ '%.2f'|format(day.revenue) }}</b></p>
<p>Monthly delivered sales: <b>${{ '%.2f'|format(month.revenue) }}</b></p>
<p style="color:#8792a2;font-size:13px">Revenue is calculated from orders marked as Delivered.</p>
</div>
</main>
</body></html>
"""

FORM = """
<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{title}} | Store Manager</title>
<style>
body{background:#f4f7fb;font-family:Arial;color:#182230;margin:0;padding:25px}
.box{max-width:650px;margin:35px auto;background:white;padding:30px;border-radius:16px;box-shadow:0 5px 25px #0001}
h1{margin-top:0}label{display:block;margin:18px 0 7px;color:#667386;font-size:14px}
input,select{width:100%;padding:12px;border:1px solid #dce3ed;border-radius:8px;box-sizing:border-box}
button{background:#3478f6;color:white;border:0;padding:13px 20px;border-radius:8px;margin-top:24px;font-weight:bold;cursor:pointer}
a{color:#3478f6;text-decoration:none;margin-left:15px}
</style></head><body><div class="box">
<h1>{{title}}</h1><p style="color:#7d8999">Enter the order details below.</p>
<form method="post">
<label>Order Number</label><input name="order_no" required value="{{o.order_no}}">
<label>Customer Name</label><input name="customer" required value="{{o.customer}}">
<label>Product</label><input name="product" required value="{{o.product}}">
<label>Quantity</label><input name="quantity" type="number" min="1" required value="{{o.quantity}}">
<label>Unit Price (USD)</label><input name="unit_price" type="number" min="0" step="0.01" required value="{{price}}">
<label>Status</label><select name="status">{% for s in statuses %}<option {% if s==o.status %}selected{% endif %}>{{s}}</option>{% endfor %}</select>
<label>Order Date</label><input name="order_date" type="date" required value="{{o.order_date}}">
<button type="submit">Save Order</button><a href="{{url_for('home')}}">Cancel</a>
</form></div></body></html>
"""

@app.route("/")
def home():
    search = request.args.get("search", "")
    orders = db.get_orders(search)
    day = db.sales_summary("day")
    month = db.sales_summary("month")
    return render_template_string(
        HTML, orders=orders, search=search,
        total=len(db.get_orders()),
        pending=sum(1 for o in db.get_orders() if o["status"]=="Pending"),
        day=day, month=month
    )

@app.route("/new", methods=["GET", "POST"])
def new_order():
    if request.method == "POST":
        try:
            db.add_order(
                request.form["order_no"], request.form["customer"],
                request.form["product"], int(request.form["quantity"]),
                request.form["unit_price"], request.form["status"],
                request.form["order_date"]
            )
            return redirect(url_for("home"))
        except Exception as e:
            return f"Could not save order: {e}", 400
    o = dict(order_no="", customer="", product="", quantity=1,
             status="Pending", order_date=__import__("datetime").date.today().isoformat())
    return render_template_string(FORM, title="Create New Order", o=o, price="0.00", statuses=STATUSES)

@app.route("/edit/<int:oid>", methods=["GET", "POST"])
def edit_order(oid):
    o = db.get_order(oid)
    if not o:
        return "Order not found", 404
    if request.method == "POST":
        try:
            db.update_order(
                oid, order_no=request.form["order_no"],
                customer=request.form["customer"], product=request.form["product"],
                quantity=int(request.form["quantity"]),
                unit_price=request.form["unit_price"],
                status=request.form["status"], order_date=request.form["order_date"]
            )
            return redirect(url_for("home"))
        except Exception as e:
            return f"Could not update order: {e}", 400
    return render_template_string(FORM, title="Edit Order", o=o,
        price=f"{o['unit_price_cents']/100:.2f}", statuses=STATUSES)

@app.route("/delete/<int:oid>")
def delete_order(oid):
    db.delete_order(oid)
    return redirect(url_for("home"))

if __name__ == "__main__":
    print("Store Order Manager is starting...")
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(host="0.0.0.0", port=5000, debug=False)
