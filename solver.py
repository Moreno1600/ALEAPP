import streamlit as st
import pandas as pd
import io

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="ALE | Accounting Logic Engine",
    page_icon="ale_logo.svg", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- 2. CUSTOM CSS (Executive UI Polish) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800;900&display=swap');

    .stApp {
        background: radial-gradient(circle at top left, #1e293b, #0f172a);
        color: #f8fafc;
        font-family: 'Open Sans', sans-serif;
    }
    .block-container {
        max-width: 1250px;
        margin: auto;
        padding-top: 2rem;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* LOGO & HEADER */
    .header-container {
        display: flex;
        align-items: center;
        padding-bottom: 1rem;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        margin-bottom: 1rem;
    }
    .ale-logo-text {
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #ffffff 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        color: transparent;
        letter-spacing: -1px;
        margin-left: 1rem;
    }
    .main-title {
        font-size: 3.5rem;
        font-weight: 900;
        background: linear-gradient(to right, #ffffff, #60a5fa); 
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        color: transparent;
        letter-spacing: -2px;
    }
    .corporate-subtext {
        font-size: 1.1rem;
        color: #94a3b8;
        font-weight: 400;
    }
    
    /* INPUT FIELDS */
    .stSelectbox, .stNumberInput { background-color: #1e293b; border-radius: 8px; }
    div[data-baseweb="select"] > div, div[data-baseweb="input"] {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        color: white !important;
    }

    /* BUTTONS */
    div.stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white !important;
        border: none;
        border-radius: 8px;
        font-weight: 700;
        padding: 0.75rem 1.5rem;
        transition: all 0.2s;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 15px rgba(37, 99, 235, 0.4);
    }

    /* METRICS & CARDS */
    div[data-testid="metric-container"] {
        background-color: #1e293b;
        border: 1px solid #334155;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; }
    [data-testid="stMetricValue"] { color: #f8fafc !important; font-weight: 700; }
    
    /* T-ACCOUNTS */
    .t-account-card {
        background-color: #1e293b;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
        border-radius: 8px;
        border: 1px solid #334155;
        border-left: 4px solid #3b82f6; 
        display: flex;
        justify-content: space-between;
    }
    .t-account-card.credit { border-left: 4px solid #10b981; }
    .acc-name { font-weight: 600; color: #f8fafc; font-size: 0.95rem; }
    .acc-val { font-family: 'Courier New', monospace; color: #cbd5e1; font-weight: 600; }

    /* FINANCIAL STATEMENT TABLES */
    .fs-row { display: flex; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid #334155; }
    .fs-header { font-weight: 800; color: #3b82f6; margin-top: 1rem; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px; }
    .fs-total { font-weight: 800; border-top: 2px solid #f8fafc; border-bottom: 4px double #f8fafc; padding: 0.8rem 0; margin-top: 0.5rem; }

    /* PROFILE SECTION */
    .profile-card {
        background-color: #1e293b;
        padding: 3rem;
        border-radius: 12px;
        border: 1px solid #334155;
        margin-top: 1rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
    }
    .profile-header {
        color: #f8fafc;
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid #3b82f6;
        display: inline-block;
        padding-bottom: 0.5rem;
    }
    .profile-text { font-size: 1.1rem; line-height: 1.8; color: #cbd5e1; margin-bottom: 2rem; }
    .profile-subtext { color: #94a3b8; font-weight: 600; margin-bottom: 0.5rem; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. SESSION STATE INITIALIZATION ---
if 'ledger' not in st.session_state:
    st.session_state.ledger = []
    
    # CPA-LEVEL ACCOUNT MAP
    st.session_state.ASSETS = [
        'Cash', 'Accounts Receivable', 'Inventory', 'Prepaid Expenses', 
        'Equipment', 'Land', 'Right-of-Use Asset', 'Investment in Securities'
    ]
    st.session_state.CONTRA_ASSETS = [
        'Accumulated Depreciation', 'Allowance for Doubtful Accounts', 'Discount on Notes Receivable'
    ]
    st.session_state.LIABILITIES = [
        'Accounts Payable', 'Unearned Revenue', 'Wages Payable', 'Interest Payable', 
        'Dividends Payable', 'Bonds Payable', 'Lease Liability', 'Warranty Liability',
        'Payroll Tax Payable', 'Notes Payable'
    ]
    st.session_state.CONTRA_LIABS = [
        'Discount on Bonds Payable'
    ]
    st.session_state.EQUITY = [
        'Common Stock', 'Retained Earnings', 'APIC', 'Preferred Stock'
    ]
    st.session_state.CONTRA_EQUITY = [
        'Treasury Stock'
    ]
    st.session_state.REVENUE = [
        'Sales Revenue', 'Service Revenue', 'Interest Revenue', 
        'Gain on Disposal', 'Unrealized Gain on Trading Sec'
    ]
    st.session_state.EXPENSES = [
        'COGS', 'Wages Expense', 'Rent Expense', 'Interest Expense', 
        'Depreciation Expense', 'Bad Debt Expense', 'Warranty Expense', 
        'Loss on Impairment', 'General Expense', 'Payroll Tax Expense',
        'Loss on Disposal', 'Unrealized Loss on Trading Sec'
    ]
    
    # Initialize all to 0.0
    all_accs = (st.session_state.ASSETS + st.session_state.CONTRA_ASSETS + 
                st.session_state.LIABILITIES + st.session_state.CONTRA_LIABS + 
                st.session_state.EQUITY + st.session_state.CONTRA_EQUITY + 
                st.session_state.REVENUE + st.session_state.EXPENSES)
    st.session_state.accounts = {acc: 0.0 for acc in all_accs}

if "txn_amount" not in st.session_state: st.session_state.txn_amount = 0.0
if "success_flag" not in st.session_state: st.session_state.success_flag = False

# --- 4. ADVANCED LOGIC ENGINE ---
def analyze_transaction(desc, amount):
    desc = desc.lower()
    entries = [] 
    logic_note = ""

    # REVENUE CYCLE
    if "performed services for cash" in desc:
        entries = [("Cash", "Service Revenue", amount)]
        logic_note = "Revenue Rec: Obligation satisfied."
    elif "performed services on account" in desc:
        entries = [("Accounts Receivable", "Service Revenue", amount)]
        logic_note = "Accrual: Revenue earned, payment deferred."
    elif "collected cash in advance" in desc:
        entries = [("Cash", "Unearned Revenue", amount)]
        logic_note = "Deferral: Liability established."
    
    # INVENTORY & COGS
    elif "purchase inventory on account" in desc:
        entries = [("Inventory", "Accounts Payable", amount)]
        logic_note = "Capitalization at cost."
    elif "sold inventory on account" in desc:
        entries = [("Accounts Receivable", "Sales Revenue", amount), ("COGS", "Inventory", amount * 0.6)]
        logic_note = "Matching Principle: Rev & COGS matched."
    elif "inventory impairment" in desc:
        entries = [("Loss on Impairment", "Inventory", amount)]
        logic_note = "LCM Conservatism: Write-down to market."

    # EXPENSES & ACCRUALS
    elif "pay wages" in desc:
        entries = [("Wages Expense", "Cash", amount)]
        logic_note = "Expense Rec: Immediate outflow."
    elif "record payroll tax accrual" in desc:
        # Employer portion of FICA/Medicare
        entries = [("Payroll Tax Expense", "Payroll Tax Payable", amount)]
        logic_note = "Matching: Accruing employer tax liability."
    elif "pay prepaid" in desc:
        entries = [("Prepaid Expenses", "Cash", amount)]
        logic_note = "Asset created (deferral)."
    
    # BAD DEBT (ALLOWANCE METHOD)
    elif "record bad debt estimate" in desc:
        entries = [("Bad Debt Expense", "Allowance for Doubtful Accounts", amount)]
        logic_note = "Matching: Estimating uncollectibles."
    elif "write-off uncollectible" in desc:
        entries = [("Allowance for Doubtful Accounts", "Accounts Receivable", amount)]
        logic_note = "Write-off: No P&L impact (already reserved)."

    # ASSETS & DISPOSALS
    elif "purchase equipment" in desc:
        entries = [("Equipment", "Cash", amount)]
        logic_note = "CapEx: Long-term asset."
    elif "record depreciation" in desc:
        entries = [("Depreciation Expense", "Accumulated Depreciation", amount)]
        logic_note = "Allocation over useful life."
    elif "sell equipment (gain)" in desc:
        # Logic: Cash (100%) vs Equip (Book Value) -> Gain plug
        # Simplifying for tool: Amount = Cash Received. Assuming Book Value is 80% of Cash.
        bv = amount * 0.8 
        gain = amount - bv
        entries = [("Cash", "Equipment", bv), ("Cash", "Gain on Disposal", gain)] # Simplified Net Entry
        logic_note = "Disposal: Asset derecognized, Gain realized."
        
    # INVESTMENTS
    elif "purchase trading securities" in desc:
        entries = [("Investment in Securities", "Cash", amount)]
        logic_note = "Asset: Recorded at cost."
    elif "fair value adj (gain)" in desc:
        entries = [("Investment in Securities", "Unrealized Gain on Trading Sec", amount)]
        logic_note = "Mark-to-Market: Value increase."
        
    # FINANCING
    elif "issue bonds at discount" in desc:
        entries = [("Cash", "Bonds Payable", amount * 0.9), ("Discount on Bonds Payable", "Bonds Payable", amount * 0.1)]
        logic_note = "Contra-Liability created."
    elif "issue common stock" in desc:
        entries = [("Cash", "Common Stock", amount)]
        logic_note = "Equity Financing."
    elif "purchase treasury stock" in desc:
        entries = [("Treasury Stock", "Cash", amount)]
        logic_note = "Contra-Equity: Reducing shares outstanding."
        
    # DIVIDENDS
    elif "declare cash dividend" in desc:
        entries = [("Retained Earnings", "Dividends Payable", amount)]
        logic_note = "Equity Reduction on declaration."
    elif "pay cash dividend" in desc:
        entries = [("Dividends Payable", "Cash", amount)]
        logic_note = "Liab settlement."
    
    return entries, logic_note

def submit_transaction():
    selected_desc = st.session_state.trans_type
    amount = st.session_state.txn_amount
    valid = amount > 0

    if valid:
        je_list, note = analyze_transaction(selected_desc, amount)
        if not je_list: return 
        
        for dr, cr, amt in je_list:
            # Update Absolute Activity for T-Charts
            if dr in st.session_state.accounts: st.session_state.accounts[dr] += amt
            if cr in st.session_state.accounts: st.session_state.accounts[cr] += amt 
            
            # Append to Ledger
            st.session_state.ledger.append({
                "Event": selected_desc, 
                "Debit": dr, 
                "Credit": cr, 
                "Amount": amt, 
                "Logic": note
            })
        
        st.session_state.txn_amount = 0.0
        st.session_state.success_flag = True

def clear_ledger():
    st.session_state.ledger = []
    st.session_state.txn_amount = 0.0
    for k in st.session_state.accounts: st.session_state.accounts[k] = 0.0

# --- 5. REPORT GENERATORS ---
def get_balance(acc):
    """Calculates the Net Balance of an account based on its normal nature."""
    debit_sum = sum(txn['Amount'] for txn in st.session_state.ledger if txn['Debit'] == acc)
    credit_sum = sum(txn['Amount'] for txn in st.session_state.ledger if txn['Credit'] == acc)
    
    # Determine Normal Balance
    # DEBIT NORMAL: Assets, Expenses, Contra-Liabs, Contra-Equity
    is_debit_normal = (acc in st.session_state.ASSETS or 
                       acc in st.session_state.EXPENSES or 
                       acc in st.session_state.CONTRA_LIABS or 
                       acc in st.session_state.CONTRA_EQUITY)
                       
    if is_debit_normal:
        return debit_sum - credit_sum 
    else:
        return credit_sum - debit_sum # CREDIT NORMAL: Liabs, Equity, Rev, Contra-Assets

def generate_financials():
    # 1. Income Statement
    revs = sum(get_balance(k) for k in st.session_state.REVENUE)
    exps = sum(get_balance(k) for k in st.session_state.EXPENSES)
    net_income = revs - exps
    
    # 2. Balance Sheet Calculation
    total_assets = sum(get_balance(k) for k in st.session_state.ASSETS) - sum(get_balance(k) for k in st.session_state.CONTRA_ASSETS)
    total_liabs = sum(get_balance(k) for k in st.session_state.LIABILITIES) - sum(get_balance(k) for k in st.session_state.CONTRA_LIABS)
    
    # Retained Earnings Logic
    re_ledger_balance = get_balance('Retained Earnings') 
    re_ending = net_income + re_ledger_balance
    
    # Equity = Common/Preferred/APIC + RE - Treasury Stock
    base_equity = sum(get_balance(k) for k in st.session_state.EQUITY if k != 'Retained Earnings')
    treasury_stock = sum(get_balance(k) for k in st.session_state.CONTRA_EQUITY) # Already positive value from get_balance
    
    total_equity = base_equity + re_ending - treasury_stock
    
    return {
        "net_income": net_income,
        "total_rev": revs,
        "total_exp": exps,
        "total_assets": total_assets,
        "total_liabs": total_liabs,
        "total_equity": total_equity,
        "re_ending": re_ending,
        "cash_balance": get_balance("Cash")
    }

def safe_progress(val):
    if val < 0.0: return 0.0
    if val > 1.0: return 1.0
    return val

# --- 6. MAIN UI ---
st.markdown("""
<div class="header-container">
    <svg width="50" height="50" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path fill-rule="evenodd" clip-rule="evenodd" d="M20 4L4 36H36L20 4ZM20 11.5L28.5 28.5H11.5L20 11.5Z" fill="#3b82f6"/>
        <rect x="14" y="23" width="12" height="4" fill="#3b82f6"/>
    </svg>
    <span class="ale-logo-text">ALE</span>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">Accounting Logic Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="corporate-subtext">GAAP Compliant | Real time Financial Reporting</div>', unsafe_allow_html=True)

# NAV
tab_dash, tab_fs, tab_ratios, tab_about = st.tabs(["ENTRY DASHBOARD", "FINANCIAL STATEMENTS", "RATIO ANALYSIS", "ABOUT ME"])

# --- TAB 1: ENTRY DASHBOARD ---
with tab_dash:
    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("Entry Engine")
        
        # ADVANCED OPTIONS LIST
        opts = [
            "--- REVENUE CYCLE ---",
            "Performed services for cash", "Performed services on account", "Collected cash in advance",
            "--- INVENTORY ---",
            "Purchase inventory on account", "Sold inventory on account", "Inventory impairment",
            "--- EXPENSES & PAYROLL ---",
            "Pay wages", "Record payroll tax accrual", "Pay prepaid",
            "--- ASSETS & INVESTMENTS ---",
            "Purchase equipment", "Record depreciation", "Sell equipment (gain)", 
            "Purchase trading securities", "Fair value adj (gain)",
            "--- BAD DEBT ---",
            "Record bad debt estimate", "Write-off uncollectible",
            "--- EQUITY & FINANCING ---",
            "Issue common stock", "Purchase treasury stock", "Declare cash dividend", 
            "Pay cash dividend", "Issue bonds at discount"
        ]
        
        sel = st.selectbox("Select Event", opts, key="trans_type")
        st.number_input("Amount ($)", min_value=0.0, step=100.0, key="txn_amount")
        
        # Disable posting for headers
        if "---" in sel:
            st.button("Post Entry", disabled=True)
        else:
            st.button("Post Entry", type="primary", on_click=submit_transaction)
        
        if st.session_state.success_flag:
            st.success("Posted to General Ledger")
            st.session_state.success_flag = False
            
        st.markdown("---")
        if st.session_state.ledger:
            df = pd.DataFrame(st.session_state.ledger)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Download Ledger (CSV)", data=csv, file_name="ALE_General_Ledger.csv", mime="text/csv")
            
        st.button("Reset System", type="secondary", on_click=clear_ledger)
            
    with c2:
        st.subheader("Live T-Accounts")
        if not st.session_state.ledger:
            st.info("Awaiting Transactions...")
        else:
            t_col1, t_col2 = st.columns(2)
            with t_col1:
                st.markdown("**ASSETS & EXPENSES (Dr)**")
                # Include Contra-Liabs and Contra-Equity here
                dr_list = (st.session_state.ASSETS + st.session_state.EXPENSES + 
                           st.session_state.CONTRA_LIABS + st.session_state.CONTRA_EQUITY)
                for acc in dr_list:
                    bal = get_balance(acc)
                    if abs(bal) > 0:
                        st.markdown(f'<div class="t-account-card"><span class="acc-name">{acc}</span><span class="acc-val">${bal:,.2f}</span></div>', unsafe_allow_html=True)
            with t_col2:
                st.markdown("**LIABILITIES, EQUITY, REV (Cr)**")
                # Include Contra-Assets here
                cr_list = (st.session_state.LIABILITIES + st.session_state.EQUITY + 
                           st.session_state.REVENUE + st.session_state.CONTRA_ASSETS)
                for acc in cr_list:
                    bal = get_balance(acc)
                    if abs(bal) > 0:
                        st.markdown(f'<div class="t-account-card credit"><span class="acc-name">{acc}</span><span class="acc-val">${bal:,.2f}</span></div>', unsafe_allow_html=True)

# --- CALCULATE FINANCIALS FOR TABS 2 & 3 ---
fin = generate_financials()

# --- TAB 2: FINANCIAL STATEMENTS ---
with tab_fs:
    col_is, col_bs, col_cf = st.columns(3)
    
    # 1. INCOME STATEMENT
    with col_is:
        st.markdown('<div class="fs-header">Income Statement</div>', unsafe_allow_html=True)
        st.caption("For the period ended")
        
        st.markdown("**REVENUES**")
        for k in st.session_state.REVENUE:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>${val:,.2f}</span></div>', unsafe_allow_html=True)
        
        st.markdown("<br>**EXPENSES**", unsafe_allow_html=True)
        for k in st.session_state.EXPENSES:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>${val:,.2f}</span></div>', unsafe_allow_html=True)
            
        st.markdown(f'<div class="fs-total"><div class="fs-row"><span>NET INCOME</span><span>${fin["net_income"]:,.2f}</span></div></div>', unsafe_allow_html=True)

    # 2. BALANCE SHEET
    with col_bs:
        st.markdown('<div class="fs-header">Balance Sheet</div>', unsafe_allow_html=True)
        
        st.markdown("**ASSETS**")
        for k in st.session_state.ASSETS:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>${val:,.2f}</span></div>', unsafe_allow_html=True)
        for k in st.session_state.CONTRA_ASSETS:
            val = get_balance(k) 
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>(${val:,.2f})</span></div>', unsafe_allow_html=True)
            
        st.markdown(f'<div class="fs-row" style="font-weight:bold; border-top:1px solid white;"><span>TOTAL ASSETS</span><span>${fin["total_assets"]:,.2f}</span></div>', unsafe_allow_html=True)
        
        st.markdown("<br>**LIABILITIES**", unsafe_allow_html=True)
        for k in st.session_state.LIABILITIES:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>${val:,.2f}</span></div>', unsafe_allow_html=True)
        for k in st.session_state.CONTRA_LIABS:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>(${val:,.2f})</span></div>', unsafe_allow_html=True)
            
        st.markdown("<br>**EQUITY**", unsafe_allow_html=True)
        st.markdown(f'<div class="fs-row"><span>Retained Earnings</span><span>${fin["re_ending"]:,.2f}</span></div>', unsafe_allow_html=True)
        for k in st.session_state.EQUITY:
            if k != "Retained Earnings": 
                val = get_balance(k)
                if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>${val:,.2f}</span></div>', unsafe_allow_html=True)
        for k in st.session_state.CONTRA_EQUITY:
            val = get_balance(k)
            if val != 0: st.markdown(f'<div class="fs-row"><span>{k}</span><span>(${val:,.2f})</span></div>', unsafe_allow_html=True)
                
        st.markdown(f'<div class="fs-total"><div class="fs-row"><span>TOTAL LIAB & EQ</span><span>${(fin["total_liabs"] + fin["total_equity"]):,.2f}</span></div></div>', unsafe_allow_html=True)

    # 3. CASH FLOW (INDIRECT)
    with col_cf:
        st.markdown('<div class="fs-header">Statement of Cash Flows</div>', unsafe_allow_html=True)
        st.caption("Indirect Method")
        
        # OPERATING
        st.markdown("**OPERATING ACTIVITIES**")
        st.markdown(f'<div class="fs-row"><span>Net Income</span><span>${fin["net_income"]:,.2f}</span></div>', unsafe_allow_html=True)
        
        # Adjustments
        deprec = get_balance("Depreciation Expense")
        if deprec > 0: st.markdown(f'<div class="fs-row"><span>+ Depreciation</span><span>${deprec:,.2f}</span></div>', unsafe_allow_html=True)
        
        # Working Capital
        wc_change = 0
        
        ar_change = get_balance("Accounts Receivable")
        if ar_change > 0: 
            st.markdown(f'<div class="fs-row"><span>(Inc) in A/R</span><span>(${ar_change:,.2f})</span></div>', unsafe_allow_html=True)
            wc_change -= ar_change
            
        inv_change = get_balance("Inventory")
        if inv_change > 0: 
            st.markdown(f'<div class="fs-row"><span>(Inc) in Inventory</span><span>(${inv_change:,.2f})</span></div>', unsafe_allow_html=True)
            wc_change -= inv_change
            
        ap_change = get_balance("Accounts Payable")
        if ap_change > 0: 
            st.markdown(f'<div class="fs-row"><span>Inc in A/P</span><span>${ap_change:,.2f}</span></div>', unsafe_allow_html=True)
            wc_change += ap_change
            
        cfo = fin["net_income"] + deprec + wc_change
        st.markdown(f'<div class="fs-row" style="font-weight:bold; border-top:1px solid white;"><span>Net Cash from Ops</span><span>${cfo:,.2f}</span></div>', unsafe_allow_html=True)

        # INVESTING
        st.markdown("<br>**INVESTING ACTIVITIES**", unsafe_allow_html=True)
        cfi = 0
        equip = get_balance("Equipment")
        if equip > 0:
            st.markdown(f'<div class="fs-row"><span>Purchase of Equip</span><span>(${equip:,.2f})</span></div>', unsafe_allow_html=True)
            cfi -= equip
        
        # Disposal logic is complex for Indirect method simplified here:
        # If we have a gain, we deduct it from Net Income. If loss, we add back.
        # This engine handles the CASH impact directly via the Ledger.
        
        # FINANCING
        st.markdown("<br>**FINANCING ACTIVITIES**", unsafe_allow_html=True)
        cff = 0
        stock = get_balance("Common Stock")
        if stock > 0:
            st.markdown(f'<div class="fs-row"><span>Issue Common Stock</span><span>${stock:,.2f}</span></div>', unsafe_allow_html=True)
            cff += stock
        
        t_stock = get_balance("Treasury Stock")
        if t_stock > 0:
             st.markdown(f'<div class="fs-row"><span>Purchase Treasury Stock</span><span>(${t_stock:,.2f})</span></div>', unsafe_allow_html=True)
             cff -= t_stock
        
        divs_activity = get_balance("Retained Earnings") 
        if divs_activity < 0:
             st.markdown(f'<div class="fs-row"><span>Dividends Paid</span><span>(${abs(divs_activity):,.2f})</span></div>', unsafe_allow_html=True)
             cff += divs_activity 
             
        net_cash = cfo + cfi + cff
        st.markdown(f'<div class="fs-total"><div class="fs-row"><span>NET INC IN CASH</span><span>${net_cash:,.2f}</span></div></div>', unsafe_allow_html=True)
        
        if round(net_cash, 2) == round(fin['cash_balance'], 2):
            st.success("Reconciled with Balance Sheet")
        else:
            st.error(f"Variance: ${(net_cash - fin['cash_balance']):,.2f}")

# --- TAB 3: RATIO ANALYSIS ---
with tab_ratios:
    st.subheader("Financial Ratios Dashboard")
    
    # Calculate Ratios
    ca = get_balance("Cash") + get_balance("Accounts Receivable") + get_balance("Inventory") + get_balance("Prepaid Expenses")
    cl = get_balance("Accounts Payable") + get_balance("Unearned Revenue") + get_balance("Wages Payable") + get_balance("Interest Payable") + get_balance("Dividends Payable") + get_balance("Warranty Liability")
    
    r1, r2, r3 = st.columns(3)
    
    with r1:
        st.markdown("#### Current Ratio")
        st.caption("Liquidity Check (Target > 1.5)")
        ratio_curr = ca / cl if cl > 0 else 0.0
        st.metric("Ratio", f"{ratio_curr:.2f}")
        st.progress(safe_progress(ratio_curr / 3))
        
    with r2:
        st.markdown("#### Profit Margin")
        st.caption("Net Income / Net Sales")
        sales = fin["total_rev"]
        margin = (fin["net_income"] / sales * 100) if sales > 0 else 0.0
        st.metric("Margin", f"{margin:.1f}%")
        st.progress(safe_progress(margin / 100))

    with r3:
        st.markdown("#### Debt-to-Equity")
        st.caption("Leverage (Total Liabs / Total Equity)")
        dte = fin["total_liabs"] / fin["total_equity"] if fin["total_equity"] > 0 else 0.0
        st.metric("D/E Ratio", f"{dte:.2f}")
        st.progress(safe_progress(dte / 2))

# --- TAB 4: ABOUT ME ---
with tab_about:
    st.markdown("""
    <div class="profile-card">
        <div class="profile-header">Hi, my name is Christian Reveles.</div>
        <div class="profile-text">
            I’m the developer behind <b>Accounting Logic Engine (ALE)</b> a project I built to help make accounting logic easier to understand and apply. I created this platform because I noticed that a lot of accounting problems are taught through memorization, even though real accounting is about logic, timing, and understanding what’s actually happening in a transaction. ALE is my way of showing how those ideas can be structured into clear rules that consistently produce the right journal entries.
            <br><br>
            As a student at the <b>University of Arkansas</b>, I updated this engine to reflect the full accounting cycle. It now handles everything from recognizing revenue and handling accruals to generating live Income Statements, Balance Sheets, and Cash Flow Statements. I also added features for real time ratio analysis and audit data exports to highlight how technology can streamline the reporting process.
            <br><br>
            I’m especially interested in financial reporting, audit, and accounting systems, and I enjoy using Python to turn complex accounting rules into tools that are practical, transparent, and actually useful.
        </div>
        <div class="profile-subtext">Connect with me:</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("###")
    col_links1, col_links2, _ = st.columns([1, 1, 2])
    with col_links1:
        st.link_button("LinkedIn: Christian Reveles", "https://www.linkedin.com/in/christian-reveles-373095324/") 
    with col_links2:
        st.link_button("Handshake: Christian Reveles", "https://uark.joinhandshake.com/profiles/christianreveles")