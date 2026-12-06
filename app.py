

import io
import zipfile
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AuditPro | Overview",
    page_icon="🛡️",
    layout="wide"
)

# ==========================================
# AUDITPRO DATABASE INITIALIZATION
# ==========================================

import sqlite3

DB_NAME = "auditpro.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Client master table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            industry TEXT,
            location TEXT,
            contact_email TEXT
        )
    """)

    # Audit engagement table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS engagements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            audit_type TEXT,
            financial_year TEXT,
            manager TEXT,
            start_date TEXT,
            end_date TEXT,
            status TEXT,
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    """)

    # Risk Control Matrix table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engagement_id INTEGER NOT NULL,
            process TEXT NOT NULL,
            risk_description TEXT NOT NULL,
            likelihood INTEGER NOT NULL,
            impact INTEGER NOT NULL,
            control_description TEXT,
            control_owner TEXT,
            control_frequency TEXT,
            residual_likelihood INTEGER,
            residual_impact INTEGER,
            status TEXT DEFAULT 'Open',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (engagement_id)
                REFERENCES engagements(id)
        )
    """)

    # Audit programme procedures; added without changing existing table data.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_procedures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engagement_id INTEGER NOT NULL,
            audit_area TEXT NOT NULL,
            objective TEXT,
            procedure TEXT NOT NULL,
            assigned_to TEXT,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'Not Started',
            result TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (engagement_id) REFERENCES engagements(id)
        )
    """)
    # Audit evidence register; additive table that preserves current database records.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engagement_id INTEGER NOT NULL,
            procedure_id INTEGER,
            evidence_title TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            reference TEXT,
            provided_by TEXT,
            collected_date TEXT,
            status TEXT NOT NULL DEFAULT 'Requested',
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (engagement_id) REFERENCES engagements(id),
            FOREIGN KEY (procedure_id) REFERENCES audit_procedures(id)
        )
    """)
    # Audit findings register; new table only, leaving existing data intact.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engagement_id INTEGER NOT NULL,
            risk_id INTEGER,
            title TEXT NOT NULL,
            condition TEXT NOT NULL,
            criteria TEXT,
            root_cause TEXT,
            impact TEXT,
            recommendation TEXT,
            owner TEXT,
            due_date TEXT,
            management_response TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (engagement_id) REFERENCES engagements(id),
            FOREIGN KEY (risk_id) REFERENCES risks(id)
        )
    """)
    # Engagement-linked financial snapshots for audit analytics; preserves existing records.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financial_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engagement_id INTEGER NOT NULL,
            reporting_period TEXT NOT NULL,
            revenue REAL NOT NULL DEFAULT 0,
            direct_costs REAL NOT NULL DEFAULT 0,
            operating_expenses REAL NOT NULL DEFAULT 0,
            total_assets REAL NOT NULL DEFAULT 0,
            current_assets REAL NOT NULL DEFAULT 0,
            current_liabilities REAL NOT NULL DEFAULT 0,
            total_liabilities REAL NOT NULL DEFAULT 0,
            equity REAL NOT NULL DEFAULT 0,
            operating_cash_flow REAL NOT NULL DEFAULT 0,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (engagement_id) REFERENCES engagements(id)
        )
    """)
    # Add sample clients on first launch
    cursor.execute("SELECT COUNT(*) FROM clients")

    if cursor.fetchone()[0] == 0:

        sample_clients = [
            (
                "Apex Manufacturing Ltd",
                "Manufacturing",
                "Mumbai",
                "finance@apex.demo"
            ),
            (
                "Nova Retail Pvt Ltd",
                "Retail",
                "Bengaluru",
                "audit@nova.demo"
            ),
            (
                "Vertex Technologies Ltd",
                "IT Services",
                "Hyderabad",
                "accounts@vertex.demo"
            )
        ]

        cursor.executemany("""
            INSERT INTO clients
            (company_name, industry, location, contact_email)
            VALUES (?, ?, ?, ?)
        """, sample_clients)

    connection.commit()
    connection.close()


# Initialize database
initialize_database()


# ---------- DESIGN SYSTEM ----------
st.markdown("""
<style>
.stApp {
    background: #F5F7FB;
}
header[data-testid="stHeader"] {
    background: #F5F7FB;
}
.block-container {
    padding: 2rem 2.5rem 3rem;
    max-width: 1600px;
}
section[data-testid="stSidebar"] {
    background: #14233F;
}
section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #34445F;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 10px;
    border-radius: 7px;
}

/* Main headings */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5,
.stApp h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5,
[data-testid="stMarkdownContainer"] h6 {
    color: #101828 !important;
    opacity: 1 !important;
}

/* Main content text */
.stApp p,
.stApp label,
.stApp span {
    color: #344054;
}

/* Metric headings */
[data-testid="stMetricLabel"] {
    color: #64748B !important;
}

/* Sidebar remains white */
section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF2;
    border-radius: 13px;
    padding: 19px 20px;
    min-height: 125px;
}
.kpi-label {
    color: #64748B;
    font-size: 13px;
    font-weight: 500;
}
.kpi-value {
    color: #172B4D;
    font-size: 30px;
    font-weight: 750;
    margin-top: 9px;
}
.kpi-note {
    color: #64748B;
    font-size: 12px;
    margin-top: 5px;
}
.section-title {
    color: #172B4D;
    font-size: 19px;
    font-weight: 700;
}
.top-note {
    color: #64748B;
    font-size: 13px;
}
/* App-wide readable notices and form controls */
/* Force Streamlit alert containers and their text to a readable light theme */
div[data-testid="stAlert"],
div[role="alert"],
.stAlert {
    background-color: #EAF2FF !important;
    color: #101828 !important;
    border: 1px solid #A9C5F5 !important;
}
div[data-testid="stAlert"] *,
div[role="alert"] *,
.stAlert * {
    background-color: transparent !important;
    color: #101828 !important;
    opacity: 1 !important;
}[data-testid="stAlert"] {
    background: #EAF2FF !important;
    color: #101828 !important;
    border: 1px solid #A9C5F5 !important;
}
[data-testid="stAlert"] * {
    color: #101828 !important;
    opacity: 1 !important;
}
[data-testid="stAlert"] svg {
    fill: #2457A7 !important;
}
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    border-color: #98A2B3 !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #667085 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- SAMPLE DATA ----------
engagements = pd.DataFrame({
    "Client": [
        "Apex Manufacturing",
        "Nova Retail",
        "Vertex Technologies",
        "Orion Healthcare",
        "Prime Logistics"
    ],
    "Audit Type": [
        "Internal Audit",
        "External Audit",
        "Risk Advisory",
        "Controls Assurance",
        "Internal Audit"
    ],
    "Status": [
        "In Progress",
        "Planning",
        "In Progress",
        "Completed",
        "Review"
    ],
    "Progress": [65, 20, 75, 100, 85]
})

risks = pd.DataFrame({
    "Severity": ["Critical", "High", "Medium", "Low"],
    "Count": [3, 11, 18, 9]
})

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("# 🛡️ AuditPro")
    st.caption("AUDIT & ASSURANCE")
    st.divider()

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Clients & Engagements",
            "Risk Assessment",
            "Audit Programme",
            "Evidence Register",
            "Audit Findings",
            "Financial Analytics",
            "Reports & Exports"
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.caption("WORKSPACE STATUS")
    st.success("System operational")
    st.caption("Version 1.0 · Demo environment")

# ---------- MAIN HEADER ----------
if page == "Overview":
    col1, col2 = st.columns([3, 1])

    with col1:
        st.title("Audit Overview")
        st.markdown(
            '<p class="top-note">Welcome back. Here is your audit portfolio summary.</p>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            '<p style="text-align:right;color:#64748B;">'
            'AUDIT PERIOD<br><b style="color:#172B4D;">FY 2026–27</b></p>',
            unsafe_allow_html=True
        )

    st.write("")

    # ---------- KPI CARDS ----------
    cards = [
        ("TOTAL CLIENTS", "12", "Registered organisations"),
        ("ACTIVE ENGAGEMENTS", "08", "Across audit functions"),
        ("HIGH RISK ITEMS", "14", "Require attention"),
        ("OPEN FINDINGS", "06", "Pending remediation")
    ]

    cols = st.columns(4)

    for col, (label, value, note) in zip(cols, cards):
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-note">{note}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # ---------- CHARTS ----------
    left, right = st.columns([1.25, 1])

    with left:
        st.markdown(
            '<div class="section-title">Engagement Status</div>',
            unsafe_allow_html=True
        )
        st.caption("Distribution of current audit engagements")

        status = (
            engagements["Status"]
            .value_counts()
            .rename_axis("Status")
            .reset_index(name="Count")
        )

        fig = px.bar(
            status,
            x="Status",
            y="Count",
            color="Status",
            color_discrete_map={
                "In Progress": "#3975D5",
                "Planning": "#9AB7E9",
                "Completed": "#269C78",
                "Review": "#E5A442"
            }
        )

        fig.update_layout(
            height=340,
            showlegend=False,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Arial", color="#344054", size=12),
            margin=dict(l=15, r=15, t=25, b=15),
            xaxis=dict(
                title="",
                tickfont=dict(color="#475467"),
                showgrid=False
            ),
            yaxis=dict(
                title="Engagements",
                tickfont=dict(color="#475467"),
                gridcolor="#EDF0F5",
                rangemode="tozero"
            )
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown(
            '<div class="section-title">Risk Distribution</div>',
            unsafe_allow_html=True
        )
        st.caption("Open risk items by severity")

        fig = px.pie(
            risks,
            names="Severity",
            values="Count",
            hole=0.68,
            color="Severity",
            color_discrete_map={
                "Critical": "#C94343",
                "High": "#E58B43",
                "Medium": "#E7B94E",
                "Low": "#299B78"
            }
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(line=dict(color="#FFFFFF", width=3))
        )

        fig.update_layout(
            height=340,
            paper_bgcolor="#FFFFFF",
            font=dict(family="Arial", color="#344054", size=12),
            legend=dict(font=dict(color="#344054")),
            margin=dict(l=10, r=10, t=20, b=10),
            annotations=[dict(
                text="<b>41</b><br><span style='font-size:11px'>TOTAL RISKS</span>",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=20, color="#172B4D")
            )]
        )

        st.plotly_chart(fig, use_container_width=True)

    # ---------- ENGAGEMENT TABLE ----------
    st.write("")
    st.markdown(
        '<div class="section-title">Recent Engagements</div>',
        unsafe_allow_html=True
    )
    st.caption("Latest audit assignments across your portfolio")

    display = engagements.copy()
    display["Progress"] = display["Progress"].astype(str) + "%"

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        height=235
    )

    st.caption(
        "AuditPro v1.0 · Independent portfolio demonstration · "
        "All displayed data is illustrative."
    )



elif page == "Clients & Engagements":

    st.title("Clients & Engagements")
    st.caption("Manage client relationships and audit assignments.")

    tab1, tab2 = st.tabs([
        "Client Directory",
        "Engagement Register"
    ])

    # ===================================
    # CLIENT DIRECTORY
    # ===================================

    with tab1:

        conn = get_connection()

        clients = pd.read_sql_query(
            "SELECT * FROM clients ORDER BY id DESC",
            conn
        )

        conn.close()

        st.subheader("Client Directory")

        c1, c2 = st.columns(2)

        c1.metric("Registered Clients", len(clients))

        search = c2.text_input(
            "Search company",
            placeholder="Enter company name..."
        )

        if search:
            clients = clients[
                clients["company_name"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            clients,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Add client
        with st.expander("＋ Register New Client"):

            with st.form("add_client_form"):

                company = st.text_input("Company Name")

                industry = st.selectbox(
                    "Industry",
                    [
                        "Manufacturing",
                        "Retail",
                        "IT Services",
                        "Banking",
                        "Healthcare",
                        "Logistics",
                        "Other"
                    ]
                )

                location = st.text_input("Location")
                email = st.text_input("Contact Email")

                submitted = st.form_submit_button(
                    "Register Client",
                    type="primary"
                )

                if submitted:

                    if not company.strip():
                        st.error("Company name is required.")

                    else:
                        conn = get_connection()

                        conn.execute("""
                            INSERT INTO clients
                            (company_name, industry, location, contact_email)
                            VALUES (?, ?, ?, ?)
                        """, (
                            company.strip(),
                            industry,
                            location.strip(),
                            email.strip()
                        ))

                        conn.commit()
                        conn.close()

                        st.success("Client registered successfully!")
                        st.rerun()

        # Edit client
        with st.expander("Edit Existing Client"):

            if not clients.empty:

                conn = get_connection()

                all_clients = pd.read_sql_query(
                    "SELECT * FROM clients ORDER BY id",
                    conn
                )

                conn.close()

                client_ids = all_clients["id"].tolist()

                selected_id = st.selectbox(
                    "Select client",
                    client_ids,
                    format_func=lambda x: all_clients.loc[
                        all_clients["id"] == x,
                        "company_name"
                    ].iloc[0]
                )

                selected = all_clients[
                    all_clients["id"] == selected_id
                ].iloc[0]

                with st.form("edit_client_form"):

                    new_name = st.text_input(
                        "Company Name",
                        value=selected["company_name"]
                    )

                    new_industry = st.text_input(
                        "Industry",
                        value=selected["industry"] or ""
                    )

                    new_location = st.text_input(
                        "Location",
                        value=selected["location"] or ""
                    )

                    new_email = st.text_input(
                        "Contact Email",
                        value=selected["contact_email"] or ""
                    )

                    update = st.form_submit_button(
                        "Save Changes"
                    )

                    if update:

                        if not new_name.strip():
                            st.error("Company name is required.")

                        else:
                            conn = get_connection()

                            conn.execute("""
                                UPDATE clients
                                SET company_name=?,
                                    industry=?,
                                    location=?,
                                    contact_email=?
                                WHERE id=?
                            """, (
                                new_name.strip(),
                                new_industry,
                                new_location,
                                new_email,
                                selected_id
                            ))

                            conn.commit()
                            conn.close()

                            st.success("Client updated.")
                            st.rerun()

            else:
                st.info("No clients available to edit.")

    # ===================================
    # ENGAGEMENT REGISTER
    # ===================================

    with tab2:

        st.subheader("Audit Engagement Register")

        conn = get_connection()

        engagements = pd.read_sql_query("""
            SELECT
                e.id,
                c.company_name AS Client,
                e.audit_type AS 'Audit Type',
                e.financial_year AS 'Financial Year',
                e.manager AS 'Engagement Manager',
                e.start_date AS 'Start Date',
                e.end_date AS 'End Date',
                e.status AS Status
            FROM engagements e
            LEFT JOIN clients c
            ON e.client_id = c.id
            ORDER BY e.id DESC
        """, conn)

        client_options = pd.read_sql_query(
            "SELECT id, company_name FROM clients ORDER BY company_name",
            conn
        )

        conn.close()

        st.metric(
            "Total Engagements",
            len(engagements)
        )

        st.dataframe(
            engagements,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Create engagement
        with st.expander("＋ Create New Audit Engagement"):

            if not client_options.empty:

                client_map = dict(zip(
                    client_options["id"],
                    client_options["company_name"]
                ))

                with st.form("add_engagement_form"):

                    client_id = st.selectbox(
                        "Select Client",
                        list(client_map.keys()),
                        format_func=lambda x: client_map[x]
                    )

                    audit_type = st.selectbox(
                        "Audit Type",
                        [
                            "External Audit",
                            "Internal Audit",
                            "Risk Advisory",
                            "Controls Assurance"
                        ]
                    )

                    financial_year = st.selectbox(
                        "Financial Year",
                        [
                            "FY 2025-26",
                            "FY 2026-27",
                            "FY 2027-28"
                        ]
                    )

                    manager = st.text_input(
                        "Engagement Manager"
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        start_date = st.date_input("Start Date")

                    with col2:
                        end_date = st.date_input("End Date")

                    status = st.selectbox(
                        "Engagement Status",
                        [
                            "Planning",
                            "In Progress",
                            "Under Review",
                            "Completed",
                            "On Hold"
                        ]
                    )

                    submitted = st.form_submit_button(
                        "Create Engagement",
                        type="primary"
                    )

                    if submitted:

                        if start_date > end_date:
                            st.error(
                                "End date must be after start date."
                            )

                        else:
                            conn = get_connection()

                            conn.execute("""
                                INSERT INTO engagements (
                                    client_id,
                                    audit_type,
                                    financial_year,
                                    manager,
                                    start_date,
                                    end_date,
                                    status
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (
                                client_id,
                                audit_type,
                                financial_year,
                                manager,
                                str(start_date),
                                str(end_date),
                                status
                            ))

                            conn.commit()
                            conn.close()

                            st.success(
                                "Audit engagement created!"
                            )

                            st.rerun()

            else:
                st.warning(
                    "Register a client before creating an engagement."
                )

        # Update engagement status
        with st.expander("Update Engagement Status"):

            if not engagements.empty:

                engagement_ids = engagements["id"].tolist()

                selected_engagement = st.selectbox(
                    "Select Engagement ID",
                    engagement_ids
                )

                new_status = st.selectbox(
                    "New Status",
                    [
                        "Planning",
                        "In Progress",
                        "Under Review",
                        "Completed",
                        "On Hold"
                    ]
                )

                if st.button("Update Status"):

                    conn = get_connection()

                    conn.execute("""
                        UPDATE engagements
                        SET status=?
                        WHERE id=?
                    """, (
                        new_status,
                        selected_engagement
                    ))

                    conn.commit()
                    conn.close()

                    st.success("Engagement status updated!")
                    st.rerun()

            else:
                st.info("Create an engagement first.")

elif page == "Risk Assessment":
    st.title("Risk Assessment")
    st.caption("Identify risks, document controls, assess residual exposure, and track remediation.")

    # Read the existing risks table and its linked engagement/client details.
    with get_connection() as conn:
        risk_data = pd.read_sql_query("""
            SELECT r.id, r.engagement_id, c.company_name AS Client,
                   e.audit_type AS "Audit Type", e.financial_year AS "Financial Year",
                   r.process AS Process, r.risk_description AS "Risk Description",
                   r.likelihood AS Likelihood, r.impact AS Impact,
                   r.control_description AS "Control Description",
                   r.control_owner AS "Control Owner",
                   r.control_frequency AS "Control Frequency",
                   r.residual_likelihood AS "Residual Likelihood",
                   r.residual_impact AS "Residual Impact", r.status AS Status,
                   r.created_at AS "Created At"
            FROM risks r
            JOIN engagements e ON e.id = r.engagement_id
            JOIN clients c ON c.id = e.client_id
            ORDER BY r.id DESC
        """, conn)
        engagement_data = pd.read_sql_query("""
            SELECT e.id, c.company_name, e.audit_type, e.financial_year
            FROM engagements e JOIN clients c ON c.id = e.client_id
            ORDER BY e.id DESC
        """, conn)

    def classify_risk(score):
        if score >= 20:
            return "Critical"
        if score >= 15:
            return "High"
        if score >= 8:
            return "Medium"
        return "Low"

    if not risk_data.empty:
        risk_data["Inherent Score"] = risk_data["Likelihood"] * risk_data["Impact"]
        risk_data["Residual Score"] = risk_data["Residual Likelihood"].fillna(0) * risk_data["Residual Impact"].fillna(0)
        risk_data["Risk Rating"] = risk_data["Inherent Score"].apply(classify_risk)
        risk_data["Residual Rating"] = risk_data["Residual Score"].apply(classify_risk)

    total = len(risk_data)
    high_critical = int((risk_data["Inherent Score"] >= 15).sum()) if total else 0
    open_count = int((risk_data["Status"] == "Open").sum()) if total else 0
    mitigated_count = int((risk_data["Status"] == "Mitigated").sum()) if total else 0
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Risks", total)
    k2.metric("High / Critical", high_critical)
    k3.metric("Open", open_count)
    k4.metric("Mitigated", mitigated_count)

    st.divider()
    st.subheader("Risk Register")
    if total:
        f1, f2, f3 = st.columns(3)
        client_filter = f1.selectbox("Client filter", ["All"] + sorted(risk_data["Client"].dropna().unique().tolist()))
        status_filter = f2.selectbox("Status filter", ["All"] + sorted(risk_data["Status"].dropna().unique().tolist()))
        rating_filter = f3.selectbox("Risk rating", ["All", "Critical", "High", "Medium", "Low"])
        shown = risk_data.copy()
        if client_filter != "All":
            shown = shown[shown["Client"] == client_filter]
        if status_filter != "All":
            shown = shown[shown["Status"] == status_filter]
        if rating_filter != "All":
            shown = shown[shown["Risk Rating"] == rating_filter]
        register_columns = ["id", "Client", "Audit Type", "Financial Year", "Process", "Risk Description", "Likelihood", "Impact", "Inherent Score", "Risk Rating", "Control Owner", "Residual Likelihood", "Residual Impact", "Residual Score", "Residual Rating", "Status"]
        st.dataframe(shown[register_columns], use_container_width=True, hide_index=True)
        st.download_button("Download filtered risk register (CSV)", shown[register_columns].to_csv(index=False).encode("utf-8-sig"), "auditpro_risk_register.csv", "text/csv")

        with st.expander("Update risk status"):
            risk_labels = {int(row.id): f"#{int(row.id)} · {row.Client} · {row.Process}" for row in risk_data.itertuples()}
            selected_risk = st.selectbox("Select risk", list(risk_labels), format_func=lambda value: risk_labels[value], key="risk_status_id")
            selected_status = st.selectbox("New status", ["Open", "In Progress", "Mitigated", "Accepted", "Closed"], key="risk_new_status")
            if st.button("Save status", type="primary"):
                with get_connection() as conn:
                    conn.execute("UPDATE risks SET status = ? WHERE id = ?", (selected_status, selected_risk))
                st.success("Risk status updated.")
                st.rerun()
    else:
        st.info("No risks have been registered yet. Add a risk below; your existing clients and engagements remain unchanged.")

    st.divider()
    st.subheader("Register a Risk")
    if not engagement_data.empty:
        engagement_map = {
            int(row.id): f"{row.company_name} · {row.audit_type or 'Audit'} · {row.financial_year or 'Year not set'} (#{int(row.id)})"
            for row in engagement_data.itertuples()
        }
        with st.form("risk_assessment_form", clear_on_submit=True):
            engagement_id = st.selectbox("Audit engagement", list(engagement_map), format_func=lambda value: engagement_map[value])
            process = st.selectbox("Business process", ["Procure-to-Pay", "Order-to-Cash", "Inventory Management", "Payroll", "Financial Reporting", "Treasury", "IT General Controls", "Fixed Assets", "Other"])
            if process == "Other":
                process = st.text_input("Specify business process")
            description = st.text_area("Risk description", placeholder="Describe what could go wrong and the potential consequence.")
            st.markdown("**Inherent risk**")
            a, b = st.columns(2)
            likelihood = a.slider("Likelihood (1–5)", 1, 5, 3, key="inherent_likelihood")
            impact = b.slider("Impact (1–5)", 1, 5, 3, key="inherent_impact")
            st.info(f"Inherent score: {likelihood * impact}/25 · {classify_risk(likelihood * impact)}")
            st.markdown("**Existing control**")
            control = st.text_area("Control description", placeholder="Describe the control, or enter 'No control identified'.")
            owner_col, freq_col = st.columns(2)
            owner = owner_col.text_input("Control owner")
            frequency = freq_col.selectbox("Control frequency", ["Daily", "Weekly", "Monthly", "Quarterly", "Annually", "Per Transaction", "Ad hoc", "Not applicable"])
            st.markdown("**Residual risk after controls**")
            c, d = st.columns(2)
            residual_likelihood = c.slider("Residual likelihood (1–5)", 1, 5, 2, key="residual_likelihood")
            residual_impact = d.slider("Residual impact (1–5)", 1, 5, 2, key="residual_impact")
            st.caption(f"Residual score: {residual_likelihood * residual_impact}/25 · {classify_risk(residual_likelihood * residual_impact)}")
            submitted = st.form_submit_button("Save risk assessment", type="primary")
            if submitted:
                if not process.strip() or not description.strip():
                    st.error("Business process and risk description are required.")
                else:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO risks (
                                engagement_id, process, risk_description, likelihood, impact,
                                control_description, control_owner, control_frequency,
                                residual_likelihood, residual_impact, status
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Open')
                        """, (engagement_id, process.strip(), description.strip(), likelihood, impact,
                              control.strip(), owner.strip(), frequency, residual_likelihood, residual_impact))
                    st.success("Risk assessment saved.")
                    st.rerun()
    else:
        st.warning("Create an engagement in Clients & Engagements before registering a risk.")

    st.divider()
    st.subheader("Inherent Risk Heatmap")
    if total:
        heatmap = risk_data.pivot_table(index="Likelihood", columns="Impact", values="id", aggfunc="count", fill_value=0)
        heatmap = heatmap.reindex(index=[1, 2, 3, 4, 5], columns=[1, 2, 3, 4, 5], fill_value=0)
        heat_fig = px.imshow(heatmap, text_auto=True, aspect="auto", color_continuous_scale="RdYlGn_r", labels={"x": "Impact", "y": "Likelihood", "color": "Risks"}, title="Number of risks by likelihood and impact")
        heat_fig.update_layout(height=420, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(heat_fig, use_container_width=True)
    else:
        st.caption("The heatmap will populate when risks are added.")
elif page == "Audit Programme":
    st.title("Audit Programme")
    st.caption("Plan audit procedures, assign owners, set due dates, and record results.")
    with get_connection() as conn:
        programme = pd.read_sql_query("""
            SELECT p.id, p.engagement_id, c.company_name AS Client,
                   e.audit_type AS "Audit Type", e.financial_year AS "Financial Year",
                   p.audit_area AS "Audit Area", p.objective AS Objective,
                   p.procedure AS Procedure, p.assigned_to AS "Assigned To",
                   p.due_date AS "Due Date", p.status AS Status, p.result AS Result,
                   p.created_at AS "Created At"
            FROM audit_procedures p
            JOIN engagements e ON e.id = p.engagement_id
            JOIN clients c ON c.id = e.client_id ORDER BY p.id DESC
        """, conn)
        programme_engagements = pd.read_sql_query("""
            SELECT e.id, c.company_name, e.audit_type, e.financial_year
            FROM engagements e JOIN clients c ON c.id = e.client_id ORDER BY e.id DESC
        """, conn)
    total_procedures = len(programme)
    completed_procedures = int((programme["Status"] == "Completed").sum()) if total_procedures else 0
    in_progress_procedures = int((programme["Status"] == "In Progress").sum()) if total_procedures else 0
    not_started_procedures = int((programme["Status"] == "Not Started").sum()) if total_procedures else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Procedures", total_procedures)
    m2.metric("Not Started", not_started_procedures)
    m3.metric("In Progress", in_progress_procedures)
    m4.metric("Completed", completed_procedures)
    if total_procedures:
        progress_pct = round(completed_procedures / total_procedures * 100)
        st.progress(progress_pct, text=f"{progress_pct}% of procedures completed")
        st.subheader("Audit Procedures")
        status_options = ["All"] + sorted(programme["Status"].dropna().unique().tolist())
        status_filter = st.selectbox("Filter by status", status_options, key="programme_status_filter")
        visible_programme = programme if status_filter == "All" else programme[programme["Status"] == status_filter]
        table_columns = ["id", "Client", "Audit Type", "Financial Year", "Audit Area", "Objective", "Procedure", "Assigned To", "Due Date", "Status", "Result"]
        st.dataframe(visible_programme[table_columns], use_container_width=True, hide_index=True)
        st.download_button("Download audit programme (CSV)", visible_programme[table_columns].to_csv(index=False).encode("utf-8-sig"), "auditpro_audit_programme.csv", "text/csv")
        with st.expander("Update procedure progress and result"):
            procedure_options = {int(row.id): f"#{int(row.id)} · {row.Client} · {row['Audit Area']} · {str(row.Procedure)[:60]}" for _, row in programme.iterrows()}
            procedure_id = st.selectbox("Select procedure", list(procedure_options), format_func=lambda value: procedure_options[value], key="programme_procedure_id")
            current_row = programme[programme["id"] == procedure_id].iloc[0]
            valid_statuses = ["Not Started", "In Progress", "Completed", "Blocked"]
            default_status = current_row["Status"] if current_row["Status"] in valid_statuses else "Not Started"
            with st.form("update_audit_procedure_form"):
                new_status = st.selectbox("Status", valid_statuses, index=valid_statuses.index(default_status))
                new_result = st.text_area("Work performed / result / notes", value=current_row["Result"] or "")
                update_procedure = st.form_submit_button("Save progress")
                if update_procedure:
                    with get_connection() as conn:
                        conn.execute("UPDATE audit_procedures SET status = ?, result = ? WHERE id = ?", (new_status, new_result.strip(), procedure_id))
                    st.success("Procedure progress saved.")
                    st.rerun()
    else:
        st.subheader("Audit Procedures")
        st.info("No audit procedures have been added yet. Create the first procedure below.")
    st.divider()
    st.subheader("Add Audit Procedure")
    if not programme_engagements.empty:
        engagement_labels = {int(row.id): f"{row.company_name} · {row.audit_type or 'Audit'} · {row.financial_year or 'Year not set'} (#{int(row.id)})" for row in programme_engagements.itertuples()}
        with st.form("add_audit_procedure_form", clear_on_submit=True):
            selected_engagement = st.selectbox("Audit engagement", list(engagement_labels), format_func=lambda value: engagement_labels[value])
            audit_area = st.selectbox("Audit area", ["Revenue", "Procurement", "Payroll", "Inventory", "Cash and Treasury", "Fixed Assets", "Financial Reporting", "IT General Controls", "Compliance", "Other"])
            if audit_area == "Other":
                audit_area = st.text_input("Specify audit area")
            objective = st.text_input("Audit objective", placeholder="What should this procedure establish?")
            procedure_text = st.text_area("Audit procedure", placeholder="Describe the steps to perform and evidence to inspect.")
            owner_col, date_col = st.columns(2)
            assigned_to = owner_col.text_input("Assigned to")
            due_date = date_col.date_input("Due date")
            add_procedure = st.form_submit_button("Add procedure", type="primary")
            if add_procedure:
                if not audit_area.strip() or not procedure_text.strip():
                    st.error("Audit area and procedure are required.")
                else:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO audit_procedures
                                (engagement_id, audit_area, objective, procedure, assigned_to, due_date)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (selected_engagement, audit_area.strip(), objective.strip(), procedure_text.strip(), assigned_to.strip(), str(due_date)))
                    st.success("Audit procedure added to the programme.")
                    st.rerun()
    else:
        st.warning("Create an engagement in Clients & Engagements before adding audit procedures.")
elif page == "Evidence Register":
    st.title("Evidence Register")
    st.caption("Log audit evidence and track requests against engagements and procedures.")
    with get_connection() as conn:
        evidence = pd.read_sql_query("""
            SELECT x.id, x.engagement_id, x.procedure_id,
                   c.company_name AS Client, e.audit_type AS "Audit Type",
                   e.financial_year AS "Financial Year",
                   p.audit_area AS "Audit Area", p.procedure AS "Related Procedure",
                   x.evidence_title AS "Evidence Title", x.evidence_type AS "Evidence Type",
                   x.reference AS Reference, x.provided_by AS "Provided By",
                   x.collected_date AS "Collected Date", x.status AS Status,
                   x.notes AS Notes, x.created_at AS "Created At"
            FROM evidence_records x
            JOIN engagements e ON e.id = x.engagement_id
            JOIN clients c ON c.id = e.client_id
            LEFT JOIN audit_procedures p ON p.id = x.procedure_id
            ORDER BY x.id DESC
        """, conn)
        evidence_engagements = pd.read_sql_query("""
            SELECT e.id, c.company_name, e.audit_type, e.financial_year
            FROM engagements e JOIN clients c ON c.id = e.client_id ORDER BY e.id DESC
        """, conn)
        procedure_data = pd.read_sql_query("""
            SELECT id, engagement_id, audit_area, procedure
            FROM audit_procedures ORDER BY id DESC
        """, conn)
    total_evidence = len(evidence)
    received_count = int((evidence["Status"] == "Received").sum()) if total_evidence else 0
    requested_count = int((evidence["Status"] == "Requested").sum()) if total_evidence else 0
    reviewed_count = int((evidence["Status"] == "Reviewed").sum()) if total_evidence else 0
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Evidence Items", total_evidence)
    k2.metric("Requested", requested_count)
    k3.metric("Received", received_count)
    k4.metric("Reviewed", reviewed_count)
    if total_evidence:
        st.subheader("Evidence Log")
        evidence_statuses = ["All"] + sorted(evidence["Status"].dropna().unique().tolist())
        evidence_filter = st.selectbox("Filter by status", evidence_statuses, key="evidence_status_filter")
        visible_evidence = evidence if evidence_filter == "All" else evidence[evidence["Status"] == evidence_filter]
        evidence_columns = ["id", "Client", "Audit Type", "Financial Year", "Audit Area", "Evidence Title", "Evidence Type", "Reference", "Provided By", "Collected Date", "Status", "Notes"]
        st.dataframe(visible_evidence[evidence_columns], use_container_width=True, hide_index=True)
        st.download_button("Download evidence register (CSV)", visible_evidence[evidence_columns].to_csv(index=False).encode("utf-8-sig"), "auditpro_evidence_register.csv", "text/csv")
        with st.expander("Update evidence status"):
            evidence_options = {int(row.id): f"#{int(row.id)} · {row.Client} · {row['Evidence Title']}" for _, row in evidence.iterrows()}
            evidence_id = st.selectbox("Select evidence item", list(evidence_options), format_func=lambda value: evidence_options[value], key="evidence_update_id")
            current_evidence_status = evidence[evidence["id"] == evidence_id].iloc[0]["Status"]
            valid_evidence_statuses = ["Requested", "Received", "Reviewed", "Not Applicable"]
            default_evidence_status = current_evidence_status if current_evidence_status in valid_evidence_statuses else "Requested"
            with st.form("update_evidence_status_form"):
                new_evidence_status = st.selectbox("Status", valid_evidence_statuses, index=valid_evidence_statuses.index(default_evidence_status))
                updated_notes = st.text_area("Notes", value=evidence[evidence["id"] == evidence_id].iloc[0]["Notes"] or "")
                save_evidence_status = st.form_submit_button("Save evidence update")
                if save_evidence_status:
                    with get_connection() as conn:
                        conn.execute("UPDATE evidence_records SET status = ?, notes = ? WHERE id = ?", (new_evidence_status, updated_notes.strip(), evidence_id))
                    st.success("Evidence record updated.")
                    st.rerun()
    else:
        st.info("No evidence items have been logged yet. Add a request or record below.")
    st.divider()
    st.subheader("Log Evidence or Request")
    if not evidence_engagements.empty:
        engagement_labels = {int(row.id): f"{row.company_name} · {row.audit_type or 'Audit'} · {row.financial_year or 'Year not set'} (#{int(row.id)})" for row in evidence_engagements.itertuples()}
        with st.form("add_evidence_record_form", clear_on_submit=True):
            engagement_id = st.selectbox("Audit engagement", list(engagement_labels), format_func=lambda value: engagement_labels[value])
            matching_procedures = procedure_data[procedure_data["engagement_id"] == engagement_id]
            procedure_options = {int(row.id): f"{row.audit_area} · {str(row.procedure)[:65]}" for row in matching_procedures.itertuples()}
            procedure_choices = [None] + list(procedure_options)
            procedure_id = st.selectbox("Related audit procedure (optional)", procedure_choices, format_func=lambda value: "Not linked to a procedure" if value is None else procedure_options[value])
            evidence_title = st.text_input("Evidence title", placeholder="e.g. April bank reconciliation")
            evidence_type = st.selectbox("Evidence type", ["Document", "Spreadsheet", "System report", "Screenshot", "Interview", "Observation", "External confirmation", "Other"])
            reference = st.text_input("File name, document ID, or secure storage reference", placeholder="Record where the evidence is stored; avoid pasting sensitive data here.")
            owner_col, date_col = st.columns(2)
            provided_by = owner_col.text_input("Provided by / custodian")
            collected_date = date_col.date_input("Date received or requested")
            evidence_status = st.selectbox("Initial status", ["Requested", "Received", "Reviewed", "Not Applicable"])
            evidence_notes = st.text_area("Notes")
            add_evidence = st.form_submit_button("Save evidence record", type="primary")
            if add_evidence:
                if not evidence_title.strip():
                    st.error("Evidence title is required.")
                else:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO evidence_records
                                (engagement_id, procedure_id, evidence_title, evidence_type,
                                 reference, provided_by, collected_date, status, notes)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (engagement_id, procedure_id, evidence_title.strip(), evidence_type,
                              reference.strip(), provided_by.strip(), str(collected_date), evidence_status, evidence_notes.strip()))
                    st.success("Evidence record saved.")
                    st.rerun()
    else:
        st.warning("Create an engagement in Clients & Engagements before logging evidence.")
elif page == "Audit Findings":
    st.title("Audit Findings")
    st.caption("Document audit observations, agree actions, assign owners, and monitor remediation.")
    with get_connection() as conn:
        findings_data = pd.read_sql_query("""
            SELECT f.id, f.engagement_id, f.risk_id, c.company_name AS Client,
                   e.audit_type AS "Audit Type", e.financial_year AS "Financial Year",
                   r.process AS "Related Risk Process", r.risk_description AS "Related Risk",
                   f.title AS Finding, f.condition AS Condition, f.criteria AS Criteria,
                   f.root_cause AS "Root Cause", f.impact AS Impact,
                   f.recommendation AS Recommendation, f.owner AS Owner,
                   f.due_date AS "Due Date", f.management_response AS "Management Response",
                   f.status AS Status, f.created_at AS "Created At"
            FROM audit_findings f
            JOIN engagements e ON e.id = f.engagement_id
            JOIN clients c ON c.id = e.client_id
            LEFT JOIN risks r ON r.id = f.risk_id
            ORDER BY f.id DESC
        """, conn)
        finding_engagements = pd.read_sql_query("""
            SELECT e.id, c.company_name, e.audit_type, e.financial_year
            FROM engagements e JOIN clients c ON c.id = e.client_id ORDER BY e.id DESC
        """, conn)
        finding_risks = pd.read_sql_query("""
            SELECT r.id, r.engagement_id, r.process, r.risk_description
            FROM risks r ORDER BY r.id DESC
        """, conn)
    finding_total = len(findings_data)
    finding_open = int((findings_data["Status"] == "Open").sum()) if finding_total else 0
    finding_progress = int((findings_data["Status"] == "In Progress").sum()) if finding_total else 0
    finding_remediated = int((findings_data["Status"] == "Remediated").sum()) if finding_total else 0
    finding_overdue = 0
    if finding_total:
        due_dates = pd.to_datetime(findings_data["Due Date"], errors="coerce")
        finding_overdue = int(((due_dates < pd.Timestamp.today().normalize()) & (~findings_data["Status"].isin(["Remediated", "Closed", "Accepted"]))).sum())
    f1, f2, f3, f4 = st.columns(4)
    f1.metric("Total Findings", finding_total)
    f2.metric("Open", finding_open)
    f3.metric("In Progress", finding_progress)
    f4.metric("Overdue", finding_overdue)
    if finding_total:
        st.subheader("Findings Register")
        finding_status_filter = st.selectbox("Filter by status", ["All"] + sorted(findings_data["Status"].dropna().unique().tolist()), key="finding_status_filter")
        visible_findings = findings_data if finding_status_filter == "All" else findings_data[findings_data["Status"] == finding_status_filter]
        finding_columns = ["id", "Client", "Audit Type", "Financial Year", "Finding", "Related Risk Process", "Impact", "Recommendation", "Owner", "Due Date", "Status", "Management Response"]
        st.dataframe(visible_findings[finding_columns], use_container_width=True, hide_index=True)
        st.download_button("Download findings register (CSV)", visible_findings[finding_columns].to_csv(index=False).encode("utf-8-sig"), "auditpro_findings_register.csv", "text/csv")
        with st.expander("Update finding status and management response"):
            finding_options = {int(row.id): f"#{int(row.id)} · {row.Client} · {row.Finding}" for _, row in findings_data.iterrows()}
            finding_id = st.selectbox("Select finding", list(finding_options), format_func=lambda value: finding_options[value], key="finding_update_id")
            selected_finding = findings_data[findings_data["id"] == finding_id].iloc[0]
            finding_statuses = ["Open", "In Progress", "Remediated", "Accepted", "Closed"]
            default_finding_status = selected_finding["Status"] if selected_finding["Status"] in finding_statuses else "Open"
            with st.form("update_finding_form"):
                updated_finding_status = st.selectbox("Status", finding_statuses, index=finding_statuses.index(default_finding_status))
                updated_response = st.text_area("Management response / progress note", value=selected_finding["Management Response"] or "")
                update_finding = st.form_submit_button("Save finding update")
                if update_finding:
                    with get_connection() as conn:
                        conn.execute("UPDATE audit_findings SET status = ?, management_response = ? WHERE id = ?", (updated_finding_status, updated_response.strip(), finding_id))
                    st.success("Finding update saved.")
                    st.rerun()
    else:
        st.info("No findings have been recorded yet. Add your first finding below.")
    st.divider()
    st.subheader("Record a Finding")
    if not finding_engagements.empty:
        engagement_labels = {int(row.id): f"{row.company_name} · {row.audit_type or 'Audit'} · {row.financial_year or 'Year not set'} (#{int(row.id)})" for row in finding_engagements.itertuples()}
        with st.form("add_audit_finding_form", clear_on_submit=True):
            finding_engagement_id = st.selectbox("Audit engagement", list(engagement_labels), format_func=lambda value: engagement_labels[value])
            matching_risks = finding_risks[finding_risks["engagement_id"] == finding_engagement_id]
            finding_risk_map = {int(row.id): f"{row.process} · {str(row.risk_description)[:65]}" for row in matching_risks.itertuples()}
            finding_risk_options = [None] + list(finding_risk_map)
            linked_risk_id = st.selectbox("Related risk (optional)", finding_risk_options, format_func=lambda value: "No linked risk" if value is None else finding_risk_map[value])
            finding_title = st.text_input("Finding title", placeholder="Short, clear summary of the issue")
            condition = st.text_area("Condition — what did the audit find?")
            criteria = st.text_area("Criteria — what requirement or expected control applies?")
            root_cause = st.text_area("Root cause — why did it happen?")
            impact = st.text_area("Impact / risk — why does it matter?")
            recommendation = st.text_area("Recommendation / agreed action")
            owner_col, due_col = st.columns(2)
            finding_owner = owner_col.text_input("Action owner")
            finding_due_date = due_col.date_input("Target completion date")
            initial_response = st.text_area("Management response (optional)")
            create_finding = st.form_submit_button("Save finding", type="primary")
            if create_finding:
                if not finding_title.strip() or not condition.strip():
                    st.error("Finding title and condition are required.")
                else:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO audit_findings
                                (engagement_id, risk_id, title, condition, criteria, root_cause,
                                 impact, recommendation, owner, due_date, management_response, status)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Open')
                        """, (finding_engagement_id, linked_risk_id, finding_title.strip(), condition.strip(), criteria.strip(), root_cause.strip(), impact.strip(), recommendation.strip(), finding_owner.strip(), str(finding_due_date), initial_response.strip()))
                    st.success("Audit finding recorded.")
                    st.rerun()
    else:
        st.warning("Create an engagement in Clients & Engagements before recording findings.")
elif page == "Reports & Exports":
    st.title("Reports & Exports")
    st.caption("Download current AuditPro registers for review, sharing, or offline working papers.")
    with get_connection() as conn:
        export_data = {
            "Clients": pd.read_sql_query("SELECT * FROM clients ORDER BY id", conn),
            "Engagements": pd.read_sql_query("""
                SELECT e.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                       e.financial_year AS "Financial Year", e.manager AS Manager,
                       e.start_date AS "Start Date", e.end_date AS "End Date", e.status AS Status
                FROM engagements e LEFT JOIN clients c ON c.id = e.client_id ORDER BY e.id
            """, conn),
            "Risks": pd.read_sql_query("""
                SELECT r.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                       e.financial_year AS "Financial Year", r.process AS Process,
                       r.risk_description AS "Risk Description", r.likelihood AS Likelihood,
                       r.impact AS Impact, r.control_description AS Control,
                       r.control_owner AS "Control Owner", r.control_frequency AS "Control Frequency",
                       r.residual_likelihood AS "Residual Likelihood",
                       r.residual_impact AS "Residual Impact", r.status AS Status, r.created_at AS "Created At"
                FROM risks r JOIN engagements e ON e.id = r.engagement_id
                LEFT JOIN clients c ON c.id = e.client_id ORDER BY r.id
            """, conn),
            "Audit_Programme": pd.read_sql_query("""
                SELECT p.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                       e.financial_year AS "Financial Year", p.audit_area AS "Audit Area",
                       p.objective AS Objective, p.procedure AS Procedure, p.assigned_to AS "Assigned To",
                       p.due_date AS "Due Date", p.status AS Status, p.result AS Result
                FROM audit_procedures p JOIN engagements e ON e.id = p.engagement_id
                LEFT JOIN clients c ON c.id = e.client_id ORDER BY p.id
            """, conn),
            "Evidence_Register": pd.read_sql_query("""
                SELECT x.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                       e.financial_year AS "Financial Year", p.audit_area AS "Audit Area",
                       x.evidence_title AS "Evidence Title", x.evidence_type AS "Evidence Type",
                       x.reference AS Reference, x.provided_by AS "Provided By",
                       x.collected_date AS "Collected Date", x.status AS Status, x.notes AS Notes
                FROM evidence_records x JOIN engagements e ON e.id = x.engagement_id
                LEFT JOIN clients c ON c.id = e.client_id
                LEFT JOIN audit_procedures p ON p.id = x.procedure_id ORDER BY x.id
            """, conn),
            "Audit_Findings": pd.read_sql_query("""
                SELECT f.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                       e.financial_year AS "Financial Year", f.title AS Finding,
                       f.condition AS Condition, f.criteria AS Criteria, f.root_cause AS "Root Cause",
                       f.impact AS Impact, f.recommendation AS Recommendation, f.owner AS Owner,
                       f.due_date AS "Due Date", f.management_response AS "Management Response",
                       f.status AS Status, r.process AS "Related Risk Process"
                FROM audit_findings f JOIN engagements e ON e.id = f.engagement_id
                LEFT JOIN clients c ON c.id = e.client_id LEFT JOIN risks r ON r.id = f.risk_id
                ORDER BY f.id
            """, conn)
        }
    with get_connection() as conn:
        export_data["Financial_Analytics"] = pd.read_sql_query("""
            SELECT s.id, c.company_name AS Client, e.audit_type AS "Audit Type",
                   s.reporting_period AS Period, s.revenue AS Revenue,
                   s.direct_costs AS "Direct Costs", s.operating_expenses AS "Operating Expenses",
                   (s.revenue - s.direct_costs - s.operating_expenses) AS "Operating Profit",
                   s.total_assets AS "Total Assets", s.current_assets AS "Current Assets",
                   s.current_liabilities AS "Current Liabilities", s.total_liabilities AS "Total Liabilities",
                   s.equity AS Equity, s.operating_cash_flow AS "Operating Cash Flow", s.notes AS Notes
            FROM financial_snapshots s JOIN engagements e ON e.id = s.engagement_id
            LEFT JOIN clients c ON c.id = e.client_id ORDER BY s.id
        """, conn)
    st.subheader("Available registers")
    summary = pd.DataFrame([{"Register": name.replace("_", " "), "Records": len(frame)} for name, frame in export_data.items()])
    st.dataframe(summary, use_container_width=True, hide_index=True)
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for register_name, register_frame in export_data.items():
            archive.writestr(f"{register_name}.csv", register_frame.to_csv(index=False).encode("utf-8-sig"))
    st.download_button("Download all registers (ZIP)", data=zip_buffer.getvalue(), file_name="auditpro_registers.zip", mime="application/zip")
    st.divider()
    st.subheader("Download one register")
    register_choice = st.selectbox("Choose a register", list(export_data), format_func=lambda value: value.replace("_", " "))
    st.download_button(f"Download {register_choice.replace('_', ' ')} (CSV)", data=export_data[register_choice].to_csv(index=False).encode("utf-8-sig"), file_name=f"auditpro_{register_choice.lower()}.csv", mime="text/csv")
    st.caption("Exports contain the records currently stored in auditpro.db. Review files before sharing them outside your audit team.")
elif page == "Financial Analytics":
    st.title("Financial Analytics")
    st.caption("Record engagement financial snapshots and review basic performance and liquidity indicators.")
    with get_connection() as conn:
        financial_data = pd.read_sql_query("""
            SELECT s.id, s.engagement_id, c.company_name AS Client,
                   e.audit_type AS "Audit Type", s.reporting_period AS Period,
                   s.revenue AS Revenue, s.direct_costs AS "Direct Costs",
                   s.operating_expenses AS "Operating Expenses",
                   (s.revenue - s.direct_costs - s.operating_expenses) AS "Operating Profit",
                   s.total_assets AS "Total Assets", s.current_assets AS "Current Assets",
                   s.current_liabilities AS "Current Liabilities",
                   s.total_liabilities AS "Total Liabilities", s.equity AS Equity,
                   s.operating_cash_flow AS "Operating Cash Flow", s.notes AS Notes
            FROM financial_snapshots s
            JOIN engagements e ON e.id = s.engagement_id
            JOIN clients c ON c.id = e.client_id
            ORDER BY s.id DESC
        """, conn)
        financial_engagements = pd.read_sql_query("""
            SELECT e.id, c.company_name, e.audit_type, e.financial_year
            FROM engagements e JOIN clients c ON c.id = e.client_id ORDER BY e.id DESC
        """, conn)
    if not financial_data.empty:
        engagement_pick = st.selectbox("Engagement", financial_data["engagement_id"].drop_duplicates().tolist(), format_func=lambda value: f"{financial_data[financial_data['engagement_id'] == value].iloc[0]['Client']} · #{int(value)}", key="analytics_engagement_filter")
        selected_financials = financial_data[financial_data["engagement_id"] == engagement_pick].copy()
        latest_financial = selected_financials.iloc[0]
        revenue_value = float(latest_financial["Revenue"] or 0)
        op_profit_value = float(latest_financial["Operating Profit"] or 0)
        cur_assets_value = float(latest_financial["Current Assets"] or 0)
        cur_liabilities_value = float(latest_financial["Current Liabilities"] or 0)
        total_liabilities_value = float(latest_financial["Total Liabilities"] or 0)
        equity_value = float(latest_financial["Equity"] or 0)
        net_margin = (op_profit_value / revenue_value * 100) if revenue_value else 0
        current_ratio = (cur_assets_value / cur_liabilities_value) if cur_liabilities_value else None
        debt_equity = (total_liabilities_value / equity_value) if equity_value else None
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Latest Revenue", f"{revenue_value:,.2f}", latest_financial["Period"])
        a2.metric("Operating Profit", f"{op_profit_value:,.2f}")
        a3.metric("Operating Margin", f"{net_margin:.1f}%")
        a4.metric("Current Ratio", f"{current_ratio:.2f}" if current_ratio is not None else "N/A")
        if debt_equity is not None:
            st.caption(f"Latest liabilities-to-equity: {debt_equity:.2f}")
        st.subheader("Financial trend")
        trend = selected_financials.sort_values("Period")
        trend_fig = px.line(trend, x="Period", y=["Revenue", "Operating Profit", "Operating Cash Flow"], markers=True, title="Revenue, operating profit, and operating cash flow")
        trend_fig.update_layout(height=380, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(trend_fig, use_container_width=True)
        st.subheader("Snapshot history")
        financial_columns = ["id", "Client", "Audit Type", "Period", "Revenue", "Direct Costs", "Operating Expenses", "Operating Profit", "Total Assets", "Current Assets", "Current Liabilities", "Total Liabilities", "Equity", "Operating Cash Flow", "Notes"]
        st.dataframe(selected_financials[financial_columns], use_container_width=True, hide_index=True)
        st.download_button("Download financial snapshots (CSV)", selected_financials[financial_columns].to_csv(index=False).encode("utf-8-sig"), "auditpro_financial_analytics.csv", "text/csv")
    else:
        st.info("No financial snapshots have been recorded yet. Add one below to start the analysis.")
    st.divider()
    st.subheader("Add Financial Snapshot")
    if not financial_engagements.empty:
        engagement_labels = {int(row.id): f"{row.company_name} · {row.audit_type or 'Audit'} · {row.financial_year or 'Year not set'} (#{int(row.id)})" for row in financial_engagements.itertuples()}
        with st.form("add_financial_snapshot_form", clear_on_submit=True):
            financial_engagement_id = st.selectbox("Audit engagement", list(engagement_labels), format_func=lambda value: engagement_labels[value])
            reporting_period = st.text_input("Reporting period", placeholder="e.g. FY 2025-26 or Q1 FY 2026-27")
            st.caption("Enter figures in one consistent currency and scale for this engagement.")
            rev_col, direct_col, op_col = st.columns(3)
            revenue = rev_col.number_input("Revenue", min_value=0.0, value=0.0, step=1000.0)
            direct_costs = direct_col.number_input("Direct costs", min_value=0.0, value=0.0, step=1000.0)
            operating_expenses = op_col.number_input("Operating expenses", min_value=0.0, value=0.0, step=1000.0)
            assets_col, current_assets_col, current_liabilities_col = st.columns(3)
            total_assets = assets_col.number_input("Total assets", min_value=0.0, value=0.0, step=1000.0)
            current_assets = current_assets_col.number_input("Current assets", min_value=0.0, value=0.0, step=1000.0)
            current_liabilities = current_liabilities_col.number_input("Current liabilities", min_value=0.0, value=0.0, step=1000.0)
            liabilities_col, equity_col, cash_col = st.columns(3)
            total_liabilities = liabilities_col.number_input("Total liabilities", min_value=0.0, value=0.0, step=1000.0)
            equity = equity_col.number_input("Equity", min_value=0.0, value=0.0, step=1000.0)
            operating_cash_flow = cash_col.number_input("Operating cash flow", value=0.0, step=1000.0)
            financial_notes = st.text_area("Notes / source")
            add_snapshot = st.form_submit_button("Save financial snapshot", type="primary")
            if add_snapshot:
                if not reporting_period.strip():
                    st.error("Reporting period is required.")
                elif current_assets > total_assets and total_assets > 0:
                    st.error("Current assets should not exceed total assets. Please check the figures.")
                elif current_liabilities > total_liabilities and total_liabilities > 0:
                    st.error("Current liabilities should not exceed total liabilities. Please check the figures.")
                else:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO financial_snapshots
                                (engagement_id, reporting_period, revenue, direct_costs,
                                 operating_expenses, total_assets, current_assets,
                                 current_liabilities, total_liabilities, equity,
                                 operating_cash_flow, notes)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (financial_engagement_id, reporting_period.strip(), revenue, direct_costs,
                              operating_expenses, total_assets, current_assets, current_liabilities,
                              total_liabilities, equity, operating_cash_flow, financial_notes.strip()))
                    st.success("Financial snapshot saved.")
                    st.rerun()
    else:
        st.warning("Create an engagement in Clients & Engagements before adding financial snapshots.")
else:
    st.title(page)

    st.info(
        f"The {page} module will be developed in the next phase."
    )
