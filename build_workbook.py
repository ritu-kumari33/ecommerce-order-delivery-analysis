import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.utils import get_column_letter

F = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3864")
SUB_FILL = PatternFill("solid", fgColor="D9E2F3")
f_title = Font(name=F, size=14, bold=True, color="1F3864")
f_hdr = Font(name=F, size=10, bold=True, color="FFFFFF")
f_body = Font(name=F, size=10)
f_bold = Font(name=F, size=10, bold=True)
f_note = Font(name=F, size=9, italic=True, color="595959")
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
PCT, DEC, INT, INR = "0.0%", "0.00", "#,##0", '"₹"#,##0'

df = pd.read_csv("data/orders_enriched.csv", parse_dates=["order_date","promised_delivery_date","actual_delivery_date"])
N = len(df); LAST = N + 1

wb = Workbook()
ws_readme = wb.active; ws_readme.title = "README"
ws_kpi = wb.create_sheet("KPI_Summary")
ws_ins = wb.create_sheet("Insights")
ws_mon = wb.create_sheet("Monthly_Trend")
ws_reg = wb.create_sheet("Region_Analysis")
ws_sta = wb.create_sheet("State_Analysis")
ws_cou = wb.create_sheet("Courier_Analysis")
ws_cat = wb.create_sheet("Category_Returns")
ws_pay = wb.create_sheet("Payment_Experience")
ws_dat = wb.create_sheet("Orders_Data")

# ---------------- Orders_Data ----------------
cols = ["order_id","customer_id","order_date","state","region","city_tier","product_category",
        "order_value_inr","payment_method","courier_partner","order_status","promised_delivery_date",
        "actual_delivery_date","return_flag","return_reason","review_score"]
helpers = ["delivery_days","delay_days","is_late","order_month"]
for j, c in enumerate(cols + helpers, 1):
    cell = ws_dat.cell(1, j, c); cell.font = f_hdr; cell.fill = HDR_FILL
    cell.alignment = Alignment(horizontal="center")
for i, r in enumerate(df[cols].itertuples(index=False), 2):
    for j, v in enumerate(r, 1):
        if pd.isna(v) or v == "": continue
        if isinstance(v, pd.Timestamp): v = v.to_pydatetime()
        elif isinstance(v, (np.integer,)): v = int(v)
        elif isinstance(v, (np.floating,)): v = float(v)
        ws_dat.cell(i, j, v)
    ws_dat.cell(i, 17, f'=IF(M{i}="","",M{i}-C{i})')
    ws_dat.cell(i, 18, f'=IF(M{i}="","",MAX(0,M{i}-L{i}))')
    ws_dat.cell(i, 19, f'=IF(M{i}="","",IF(M{i}>L{i},1,0))')
    ws_dat.cell(i, 20, f'=MONTH(C{i})')
    for j in (3, 12, 13): ws_dat.cell(i, j).number_format = "dd-mmm-yyyy"
    ws_dat.cell(i, 8).number_format = INT
ws_dat.freeze_panes = "A2"; ws_dat.auto_filter.ref = f"A1:T{LAST}"
for j, wdt in enumerate([11,11,13,15,11,9,15,13,13,13,12,16,16,10,18,10,13,10,8,11], 1):
    ws_dat.column_dimensions[get_column_letter(j)].width = wdt

def R(col): return f"Orders_Data!${col}$2:${col}${LAST}"
ID, DT, REG, TIER, CAT, VAL, PAY, COU, STA, RET, RSN, REV, DLV, DLY, LATE, MON = (
    R("A"), R("C"), R("E"), R("F"), R("G"), R("H"), R("I"), R("J"), R("K"), R("N"), R("O"), R("P"),
    R("Q"), R("R"), R("S"), R("T"))
STATE = R("D")

def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = f_title
    if sub: ws["A2"] = sub; ws["A2"].font = f_note

def header(ws, row, labels):
    for j, l in enumerate(labels, 1):
        c = ws.cell(row, j, l); c.font = f_hdr; c.fill = HDR_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BORDER
    ws.row_dimensions[row].height = 30

def put(ws, row, col, val, fmt=None, bold=False):
    c = ws.cell(row, col, val); c.font = f_bold if bold else f_body; c.border = BORDER
    if fmt: c.number_format = fmt
    return c

def widths(ws, ws_list):
    for j, w in enumerate(ws_list, 1): ws.column_dimensions[get_column_letter(j)].width = w

def style_chart(ch, ttl, xt=None, yt=None, w=16, h=8):
    ch.title = ttl; ch.title.overlay = False
    ch.roundedCorners = False; ch.width = w; ch.height = h
    ch.x_axis.delete = False; ch.y_axis.delete = False
    if xt: ch.x_axis.title = xt; ch.x_axis.title.overlay = False
    if yt: ch.y_axis.title = yt; ch.y_axis.title.overlay = False
    if ch.legend is not None: ch.legend.overlay = False

# ---------------- KPI_Summary ----------------
title(ws_kpi, "KPI Summary - E-commerce Orders (Jan-Dec 2025)", "All values are live formulas on Orders_Data. Simulated dataset.")
header(ws_kpi, 4, ["KPI", "Value", "Definition"])
k = [
 ("Total orders", f"=COUNTA({ID})", INT, "All orders placed"),
 ("Delivered orders", f'=COUNTIF({STA},"Delivered")', INT, "Orders with status = Delivered"),
 ("Cancelled orders", f'=COUNTIF({STA},"Cancelled")', INT, "Orders with status = Cancelled"),
 ("Order completion rate", "=B6/B5", PCT, "Delivered / Total orders"),
 ("Cancellation rate", "=B7/B5", PCT, "Cancelled / Total orders"),
 ("Avg delivery time (days)", f"=AVERAGE({DLV})", DEC, "Average of (actual delivery date - order date), delivered orders"),
 ("Late delivery rate", f"=SUM({LATE})/B6", PCT, "Delivered after promised date / Delivered orders"),
 ("Avg delay of late orders (days)", f"=AVERAGEIF({LATE},1,{DLY})", DEC, "Average days beyond promised date, late orders only"),
 ("Return rate", f"=SUM({RET})/B6", PCT, "Returned orders / Delivered orders"),
 ("Avg review score (1-5)", f"=AVERAGE({REV})", DEC, "Average of submitted reviews (about 65% of delivered orders have one)"),
 ("Delivered order value (INR)", f'=SUMIFS({VAL},{STA},"Delivered")', INR, "Sum of order value, delivered orders"),
 ("Avg order value (INR)", "=B15/B6", INR, "Delivered order value / Delivered orders"),
]
for i, (l, fml, fmt, d) in enumerate(k, 5):
    put(ws_kpi, i, 1, l, bold=True); put(ws_kpi, i, 2, fml, fmt); put(ws_kpi, i, 3, d)
widths(ws_kpi, [34, 16, 70])

# ---------------- Monthly_Trend ----------------
title(ws_mon, "Monthly Trend", "Month = order month (2025). Late % and Return % use delivered orders as denominator.")
header(ws_mon, 4, ["Month #", "Month", "Orders", "Delivered", "Cancelled", "Cancel %", "Avg Delivery Days", "Late Delivery %", "Return %"])
mn = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
for m in range(1, 13):
    r = m + 4
    put(ws_mon, r, 1, m); put(ws_mon, r, 2, mn[m-1])
    put(ws_mon, r, 3, f"=COUNTIFS({MON},A{r})", INT)
    put(ws_mon, r, 4, f'=COUNTIFS({MON},A{r},{STA},"Delivered")', INT)
    put(ws_mon, r, 5, f'=COUNTIFS({MON},A{r},{STA},"Cancelled")', INT)
    put(ws_mon, r, 6, f"=E{r}/C{r}", PCT)
    put(ws_mon, r, 7, f"=AVERAGEIFS({DLV},{MON},A{r})", DEC)
    put(ws_mon, r, 8, f"=SUMIFS({LATE},{MON},A{r})/D{r}", PCT)
    put(ws_mon, r, 9, f"=SUMIFS({RET},{MON},A{r})/D{r}", PCT)
put(ws_mon, 17, 2, "Total", bold=True)
put(ws_mon, 17, 3, "=SUM(C5:C16)", INT, True); put(ws_mon, 17, 4, "=SUM(D5:D16)", INT, True); put(ws_mon, 17, 5, "=SUM(E5:E16)", INT, True)
widths(ws_mon, [9, 9, 10, 11, 11, 10, 14, 14, 10])
c1 = BarChart(); c1.type = "col"
c1.add_data(Reference(ws_mon, min_col=3, min_row=4, max_row=16), titles_from_data=True)
c1.set_categories(Reference(ws_mon, min_col=2, min_row=5, max_row=16))
style_chart(c1, "Orders by Month", "Month", "Orders"); c1.legend = None
ws_mon.add_chart(c1, "K4")
c2 = LineChart()
c2.add_data(Reference(ws_mon, min_col=8, min_row=4, max_row=16), titles_from_data=True)
c2.set_categories(Reference(ws_mon, min_col=2, min_row=5, max_row=16))
style_chart(c2, "Late Delivery % by Month", "Month", "Late %"); c2.legend = None
c2.y_axis.number_format = "0%"
ws_mon.add_chart(c2, "K21")

# generic dimension table
def dim_table(ws, start_row, label, crit_rng, items, with_review=False):
    hdr = [label, "Orders", "Delivered", "Avg Delivery Days", "Late Delivery %", "Cancel %", "Return %"]
    if with_review: hdr.append("Avg Review (1-5)")
    header(ws, start_row, hdr)
    for i, it in enumerate(items, start_row + 1):
        put(ws, i, 1, it, bold=True)
        put(ws, i, 2, f"=COUNTIFS({crit_rng},A{i})", INT)
        put(ws, i, 3, f'=COUNTIFS({crit_rng},A{i},{STA},"Delivered")', INT)
        put(ws, i, 4, f"=AVERAGEIFS({DLV},{crit_rng},A{i})", DEC)
        put(ws, i, 5, f"=SUMIFS({LATE},{crit_rng},A{i})/C{i}", PCT)
        put(ws, i, 6, f'=COUNTIFS({crit_rng},A{i},{STA},"Cancelled")/B{i}', PCT)
        put(ws, i, 7, f"=SUMIFS({RET},{crit_rng},A{i})/C{i}", PCT)
        if with_review: put(ws, i, 8, f"=AVERAGEIFS({REV},{crit_rng},A{i})", DEC)

# ---------------- Region_Analysis ----------------
title(ws_reg, "Region & City-Tier Delivery Performance", "Regions sorted by late-delivery % (highest first, based on the data at build time).")
regs = ["Northeast","East","Central","North","South","West"]
dim_table(ws_reg, 4, "Region", REG, regs)
dim_table(ws_reg, 13, "City Tier", TIER, ["Tier 1","Tier 2","Tier 3"])
widths(ws_reg, [16, 10, 11, 16, 15, 11, 11])
c = BarChart(); c.type = "col"
c.add_data(Reference(ws_reg, min_col=5, min_row=4, max_row=10), titles_from_data=True)
c.set_categories(Reference(ws_reg, min_col=1, min_row=5, max_row=10))
style_chart(c, "Late Delivery % by Region", "Region", "Late %"); c.legend = None; c.y_axis.number_format = "0%"
ws_reg.add_chart(c, "J4")

# ---------------- State_Analysis ----------------
title(ws_sta, "State-wise Delivery Performance", "Sorted by late-delivery % (highest first, based on the data at build time).")
st = (df.groupby("state").apply(lambda g: (g["is_late"].sum() / g["actual_delivery_date"].notna().sum()))
        .sort_values(ascending=False).index.tolist())
st_reg = df.drop_duplicates("state").set_index("state")["region"].to_dict()
header(ws_sta, 4, ["State", "Region", "Orders", "Delivered", "Avg Delivery Days", "Late Delivery %", "Cancel %", "Return %"])
for i, s in enumerate(st, 5):
    put(ws_sta, i, 1, s, bold=True); put(ws_sta, i, 2, st_reg[s])
    put(ws_sta, i, 3, f"=COUNTIFS({STATE},A{i})", INT)
    put(ws_sta, i, 4, f'=COUNTIFS({STATE},A{i},{STA},"Delivered")', INT)
    put(ws_sta, i, 5, f"=AVERAGEIFS({DLV},{STATE},A{i})", DEC)
    put(ws_sta, i, 6, f"=SUMIFS({LATE},{STATE},A{i})/D{i}", PCT)
    put(ws_sta, i, 7, f'=COUNTIFS({STATE},A{i},{STA},"Cancelled")/C{i}', PCT)
    put(ws_sta, i, 8, f"=SUMIFS({RET},{STATE},A{i})/D{i}", PCT)
last_st = 4 + len(st)
widths(ws_sta, [18, 12, 10, 11, 16, 15, 11, 11])
c = BarChart(); c.type = "bar"
c.add_data(Reference(ws_sta, min_col=6, min_row=4, max_row=last_st), titles_from_data=True)
c.set_categories(Reference(ws_sta, min_col=1, min_row=5, max_row=last_st))
style_chart(c, "Late Delivery % by State", None, "Late %", 16, 11); c.legend = None
c.y_axis.number_format = "0%"; c.x_axis.scaling.orientation = "maxMin"
ws_sta.add_chart(c, "J4")

# ---------------- Courier_Analysis ----------------
title(ws_cou, "Courier Partner Performance", "Courier names are fictional (simulated data).")
cour = ["QuickMove","EcoShip","RapidX","SwiftLine"]
dim_table(ws_cou, 4, "Courier Partner", COU, cour, with_review=True)
widths(ws_cou, [18, 10, 11, 16, 15, 11, 11, 15])
c = BarChart(); c.type = "col"
c.add_data(Reference(ws_cou, min_col=5, min_row=4, max_row=8), titles_from_data=True)
c.set_categories(Reference(ws_cou, min_col=1, min_row=5, max_row=8))
style_chart(c, "Late Delivery % by Courier", "Courier", "Late %"); c.legend = None; c.y_axis.number_format = "0%"
ws_cou.add_chart(c, "A11")

# ---------------- Category_Returns ----------------
title(ws_cat, "Returns by Product Category & Return Reasons", "Return rate = returned orders / delivered orders.")
cats = ["Fashion","Footwear","Electronics","Home & Kitchen","Beauty","Books","Grocery"]
header(ws_cat, 4, ["Category", "Delivered", "Returned", "Return Rate", "Avg Order Value (INR)", "Late Delivery %"])
for i, ct in enumerate(cats, 5):
    put(ws_cat, i, 1, ct, bold=True)
    put(ws_cat, i, 2, f'=COUNTIFS({CAT},A{i},{STA},"Delivered")', INT)
    put(ws_cat, i, 3, f"=SUMIFS({RET},{CAT},A{i})", INT)
    put(ws_cat, i, 4, f"=C{i}/B{i}", PCT)
    put(ws_cat, i, 5, f'=AVERAGEIFS({VAL},{CAT},A{i},{STA},"Delivered")', INR)
    put(ws_cat, i, 6, f"=SUMIFS({LATE},{CAT},A{i})/B{i}", PCT)
header(ws_cat, 15, ["Return Reason", "Returns", "Share of Returns"])
reasons = df.loc[df["return_flag"] == 1, "return_reason"].value_counts().index.tolist()
for i, rs in enumerate(reasons, 16):
    put(ws_cat, i, 1, rs, bold=True)
    put(ws_cat, i, 2, f"=COUNTIFS({RSN},A{i})", INT)
    put(ws_cat, i, 3, f"=B{i}/$B${16+len(reasons)}", PCT)
tr = 16 + len(reasons)
put(ws_cat, tr, 1, "Total", bold=True); put(ws_cat, tr, 2, f"=SUM(B16:B{tr-1})", INT, True); put(ws_cat, tr, 3, f"=SUM(C16:C{tr-1})", PCT, True)
widths(ws_cat, [20, 11, 11, 13, 20, 16])
c = BarChart(); c.type = "col"
c.add_data(Reference(ws_cat, min_col=4, min_row=4, max_row=11), titles_from_data=True)
c.set_categories(Reference(ws_cat, min_col=1, min_row=5, max_row=11))
style_chart(c, "Return Rate by Category", "Category", "Return rate"); c.legend = None; c.y_axis.number_format = "0%"
ws_cat.add_chart(c, "H4")

# ---------------- Payment_Experience ----------------
title(ws_pay, "Payment Method, Customer Experience & Festive Season Impact")
header(ws_pay, 4, ["Payment Method", "Orders", "Cancelled", "Cancel %"])
for i, p in enumerate(["COD","Card","UPI","Net Banking"], 5):
    put(ws_pay, i, 1, p, bold=True)
    put(ws_pay, i, 2, f"=COUNTIFS({PAY},A{i})", INT)
    put(ws_pay, i, 3, f'=COUNTIFS({PAY},A{i},{STA},"Cancelled")', INT)
    put(ws_pay, i, 4, f"=C{i}/B{i}", PCT)
header(ws_pay, 11, ["Delivery Status", "Delivered Orders", "Avg Review (1-5)", "Return Rate"])
for i, (lab, flag) in enumerate([("On-time", 0), ("Late", 1)], 12):
    put(ws_pay, i, 1, lab, bold=True)
    put(ws_pay, i, 2, f"=COUNTIFS({LATE},{flag})", INT)
    put(ws_pay, i, 3, f"=AVERAGEIFS({REV},{LATE},{flag})", DEC)
    put(ws_pay, i, 4, f"=SUMIFS({RET},{LATE},{flag})/B{i}", PCT)
header(ws_pay, 17, ["Period", "Orders", "Delivered", "Late Delivery %"])
for i, (lab, crit) in enumerate([("Jan-Sep", '"<=9"'), ("Festive (Oct-Dec)", '">=10"')], 18):
    put(ws_pay, i, 1, lab, bold=True)
    put(ws_pay, i, 2, f"=COUNTIFS({MON},{crit})", INT)
    put(ws_pay, i, 3, f'=COUNTIFS({MON},{crit},{STA},"Delivered")', INT)
    put(ws_pay, i, 4, f"=SUMIFS({LATE},{MON},{crit})/C{i}", PCT)
widths(ws_pay, [22, 17, 17, 15])

# ---------------- Insights (formula-driven text) ----------------
title(ws_ins, "Key Insights & Recommendations", "Findings below are formulas, so they update if the data changes. Recommendations are analyst judgement.")
def top(sheet, label_col, val_col, r1, r2):
    return (f"INDEX({sheet}!${label_col}${r1}:${label_col}${r2},MATCH(MAX({sheet}!${val_col}${r1}:${val_col}${r2}),{sheet}!${val_col}${r1}:${val_col}${r2},0))",
            f"MAX({sheet}!${val_col}${r1}:${val_col}${r2})")
rl, rv = top("Region_Analysis", "A", "E", 5, 10)
sl, sv = top("State_Analysis", "A", "F", 5, last_st)
cl, cv = top("Courier_Analysis", "A", "E", 5, 8)
tl, tv = top("Category_Returns", "A", "D", 5, 11)
ins = [
 f'="1. Overall, "&TEXT(KPI_Summary!B11,"0.0%")&" of delivered orders arrived late; average delivery time is "&TEXT(KPI_Summary!B10,"0.0")&" days and "&TEXT(KPI_Summary!B9,"0.0%")&" of orders were cancelled."',
 f'="2. "&{rl}&" has the highest late-delivery rate ("&TEXT({rv},"0.0%")&"); the worst state is "&{sl}&" ("&TEXT({sv},"0.0%")&")."',
 f'="3. Courier "&{cl}&" is the weakest partner with "&TEXT({cv},"0.0%")&" late deliveries, versus "&TEXT(MIN(Courier_Analysis!E5:E8),"0.0%")&" for the best partner."',
 f'="4. Late deliveries hurt experience: average review is "&TEXT(Payment_Experience!C13,"0.00")&" for late orders vs "&TEXT(Payment_Experience!C12,"0.00")&" for on-time orders; return rate is "&TEXT(Payment_Experience!D13,"0.0%")&" vs "&TEXT(Payment_Experience!D12,"0.0%")&"."',
 f'="5. Festive season (Oct-Dec) late rate is "&TEXT(Payment_Experience!D19,"0.0%")&" vs "&TEXT(Payment_Experience!D18,"0.0%")&" in Jan-Sep, so peak-volume capacity is a bottleneck."',
 f'="6. COD orders are cancelled at "&TEXT(Payment_Experience!D5,"0.0%")&" vs "&TEXT(Payment_Experience!D7,"0.0%")&" for UPI."',
 f'="7. "&{tl}&" has the highest return rate ("&TEXT({tv},"0.0%")&"); the top return reason overall is "&Category_Returns!A16&" ("&TEXT(Category_Returns!C16,"0.0%")&" of returns)."',
]
ws_ins["A4"] = "Findings"; ws_ins["A4"].font = f_bold; ws_ins["A4"].fill = SUB_FILL
for i, t in enumerate(ins, 5):
    ws_ins.cell(i, 1, t).font = f_body; ws_ins.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws_ins.row_dimensions[i].height = 32
ws_ins["A13"] = "Recommendations"; ws_ins["A13"].font = f_bold; ws_ins["A13"].fill = SUB_FILL
recs = [
 "1. Shift volume away from the weakest courier in high-delay regions (or renegotiate SLAs with penalties) and add a regional backup carrier for the Northeast and East.",
 "2. Set longer, realistic promised dates for high-delay regions and Tier-3 cities, and send proactive delay notifications to protect review scores.",
 "3. Build festive-season capacity early (extra carriers, buffer stock closer to demand, earlier cut-off times) because late deliveries jump in Oct-Dec.",
 "4. Reduce COD cancellations with order-confirmation calls/OTP and by nudging customers to prepaid payment with small incentives.",
 "5. For Fashion and Footwear, improve size guides and product images to cut size/fit returns, the largest single return reason.",
]
for i, t in enumerate(recs, 14):
    ws_ins.cell(i, 1, t).font = f_body; ws_ins.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws_ins.row_dimensions[i].height = 32
ws_ins.column_dimensions["A"].width = 130

# ---------------- README ----------------
title(ws_readme, "E-commerce Order & Delivery Experience Analysis")
lines = [
 ("Objective", "Evaluate order fulfilment, delivery delays, cancellations and return trends, identify delivery bottlenecks, and propose data-driven improvements."),
 ("Tools", "SQL (SQLite) for analysis, Excel for pivot-style summaries and charts, Power BI for the interactive dashboard."),
 ("Dataset", "SIMULATED data: 12,000 orders and 3,500 customers across 17 Indian states, Jan-Dec 2025 (generated with a fixed random seed; see generate_data.py). Courier names are fictional."),
 ("Late delivery", "Actual delivery date is later than the promised delivery date (delivered orders only)."),
 ("Return rate", "Returned orders / Delivered orders. Cancellation rate = Cancelled / Total orders."),
 ("Review score", "Only about 65% of delivered orders have a review; averages ignore blanks."),
 ("Sheets", "KPI_Summary, Insights, Monthly_Trend, Region_Analysis, State_Analysis, Courier_Analysis, Category_Returns, Payment_Experience, Orders_Data (raw data + 4 helper columns Q:T)."),
 ("How it works", "Every number on the analysis sheets is an Excel formula (COUNTIFS/SUMIFS/AVERAGEIFS) on Orders_Data. Helper columns: delivery_days, delay_days, is_late, order_month."),
]
for i, (a, b) in enumerate(lines, 3):
    ws_readme.cell(i, 1, a).font = f_bold
    c = ws_readme.cell(i, 2, b); c.font = f_body; c.alignment = Alignment(wrap_text=True, vertical="top")
    ws_readme.row_dimensions[i].height = 44
widths(ws_readme, [18, 110])

wb.save("Ecommerce_Order_Delivery_Analysis.xlsx")
print("saved", last_st, reasons)
