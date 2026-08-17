from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="HR Analytics Dashboard",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# DATA FILE
# ============================================================

DATA_FILE = Path(
    "WA_Fn-UseC_-HR-Employee-Attrition.csv"
)


# ============================================================
# DARK PROFESSIONAL COLOR PALETTE
# ============================================================

DARK_BLUE = "#1E3A5F"
DARK_NAVY = "#172B4D"
SLATE = "#334E68"
DARK_TEAL = "#155E75"
DARK_PURPLE = "#4C3A6D"
DARK_GREEN = "#166534"

TEXT_COLOR = "#1F2937"
GRID_COLOR = "#CBD5E1"
BACKGROUND_COLOR = "#F8FAFC"


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data(file_source):

    if isinstance(file_source, (str, Path)):
        return pd.read_csv(file_source)

    return pd.read_csv(file_source)


# ============================================================
# CLEAN DATA
# ============================================================

def clean_data(df):

    df = df.copy()

    # Clean column names
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    # Common column-name corrections
    rename_map = {
        "Employee ID": "EmployeeNumber",
        "EmployeeID": "EmployeeNumber",
        "Monthly Income": "MonthlyIncome",
        "Job Role": "JobRole",
        "Job Level": "JobLevel",
        "Years at Company": "YearsAtCompany",
        "Attrition ": "Attrition",
    }

    df.rename(
        columns={
            old: new
            for old, new in rename_map.items()
            if old in df.columns
        },
        inplace=True,
    )

    # Numeric columns
    numeric_columns = [
        "Age",
        "MonthlyIncome",
        "JobLevel",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "WorkLifeBalance",
        "DistanceFromHome",
        "PerformanceRating",
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce",
            )

    # Text columns
    text_columns = [
        "Attrition",
        "Department",
        "JobRole",
        "Gender",
        "OverTime",
        "MaritalStatus",
        "BusinessTravel",
        "EducationField",
    ]

    for column in text_columns:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype(str)
                .str.strip()
            )

    # Standardize Attrition
    if "Attrition" in df.columns:

        df["Attrition"] = (
            df["Attrition"]
            .str.title()
        )

    return df


# ============================================================
# LOAD CSV
# ============================================================

st.sidebar.title("👥 HR Analytics")

st.sidebar.caption(
    "Employee Workforce Intelligence"
)

uploaded_file = st.sidebar.file_uploader(
    "Upload HR CSV",
    type=["csv"],
)


if uploaded_file is not None:

    df = load_data(uploaded_file)

elif DATA_FILE.exists():

    df = load_data(DATA_FILE)

else:

    df = None


# ============================================================
# NO DATA
# ============================================================

if df is None:

    st.title("👥 HR Analytics Dashboard")

    st.info(
        "Please upload your HR CSV file from the sidebar."
    )

    st.stop()


# ============================================================
# CLEAN DATA
# ============================================================

df = clean_data(df)


# ============================================================
# HEADER
# ============================================================

st.title("👥 HR Analytics Dashboard")

st.caption(
    "Interactive analysis of workforce, attrition, "
    "compensation, demographics and employee records."
)

st.divider()


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.divider()

st.sidebar.header("🔎 Filters")

filtered = df.copy()


# ============================================================
# CATEGORICAL FILTER FUNCTION
# ============================================================

def apply_filter(
    dataframe,
    column,
    label,
):

    if column not in dataframe.columns:

        return dataframe

    values = sorted(
        dataframe[column]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options=values,
        default=values,
    )

    if selected:

        dataframe = dataframe[
            dataframe[column]
            .astype(str)
            .isin(selected)
        ]

    return dataframe


# Department
filtered = apply_filter(
    filtered,
    "Department",
    "Department",
)


# Job Role
filtered = apply_filter(
    filtered,
    "JobRole",
    "Job Role",
)


# Gender
filtered = apply_filter(
    filtered,
    "Gender",
    "Gender",
)


# Overtime
filtered = apply_filter(
    filtered,
    "OverTime",
    "Overtime",
)


# Marital Status
filtered = apply_filter(
    filtered,
    "MaritalStatus",
    "Marital Status",
)


# ============================================================
# AGE FILTER
# ============================================================

if "Age" in filtered.columns:

    age_values = filtered["Age"].dropna()

    if not age_values.empty:

        minimum_age = int(
            age_values.min()
        )

        maximum_age = int(
            age_values.max()
        )

        if minimum_age < maximum_age:

            age_range = st.sidebar.slider(
                "Age Range",
                min_value=minimum_age,
                max_value=maximum_age,
                value=(
                    minimum_age,
                    maximum_age,
                ),
            )

            filtered = filtered[
                filtered["Age"].between(
                    age_range[0],
                    age_range[1],
                )
            ]


# ============================================================
# MONTHLY INCOME FILTER
# ============================================================

if "MonthlyIncome" in filtered.columns:

    income_values = (
        filtered["MonthlyIncome"]
        .dropna()
    )

    if not income_values.empty:

        minimum_income = int(
            income_values.min()
        )

        maximum_income = int(
            income_values.max()
        )

        if minimum_income < maximum_income:

            income_step = max(
                1,
                (
                    maximum_income
                    - minimum_income
                ) // 100,
            )

            income_range = st.sidebar.slider(
                "Monthly Income",
                min_value=minimum_income,
                max_value=maximum_income,
                value=(
                    minimum_income,
                    maximum_income,
                ),
                step=income_step,
            )

            filtered = filtered[
                filtered[
                    "MonthlyIncome"
                ].between(
                    income_range[0],
                    income_range[1],
                )
            ]


# ============================================================
# FILTER RESULT
# ============================================================

st.sidebar.divider()

st.sidebar.metric(
    "Employees Selected",
    f"{len(filtered):,}",
)


# ============================================================
# KPI CALCULATIONS
# ============================================================

total_employees = len(filtered)


# Attrition
if (
    "Attrition" in filtered.columns
    and total_employees > 0
):

    attrition_count = int(
        (
            filtered["Attrition"]
            == "Yes"
        ).sum()
    )

    attrition_rate = (
        attrition_count
        / total_employees
        * 100
    )

else:

    attrition_count = 0
    attrition_rate = 0


# Average age
if "Age" in filtered.columns:

    average_age = (
        filtered["Age"]
        .mean()
    )

else:

    average_age = 0


# Average income
if "MonthlyIncome" in filtered.columns:

    average_income = (
        filtered["MonthlyIncome"]
        .mean()
    )

else:

    average_income = 0


# Average tenure
if "YearsAtCompany" in filtered.columns:

    average_tenure = (
        filtered["YearsAtCompany"]
        .mean()
    )

else:

    average_tenure = 0


# ============================================================
# KPI SECTION
# ============================================================

st.subheader("📌 Workforce KPIs")

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)


with kpi1:

    st.metric(
        "👥 Total Employees",
        f"{total_employees:,}",
    )


with kpi2:

    st.metric(
        "🚪 Attrition Rate",
        f"{attrition_rate:.1f}%",
        help=(
            f"{attrition_count:,} "
            "employees left."
        ),
    )


with kpi3:

    st.metric(
        "🎂 Average Age",
        f"{average_age:.1f} years",
    )


with kpi4:

    st.metric(
        "💰 Average Monthly Income",
        f"₹{average_income:,.0f}",
    )


with kpi5:

    st.metric(
        "📅 Average Tenure",
        f"{average_tenure:.1f} years",
    )


st.divider()


# ============================================================
# CHART FORMATTING
# ============================================================

def format_chart(
    fig,
    height=430,
    background=BACKGROUND_COLOR,
):

    fig.update_layout(
        template="plotly_white",
        height=height,

        margin=dict(
            l=55,
            r=35,
            t=75,
            b=55,
        ),

        font=dict(
            family="Arial",
            size=12,
            color=TEXT_COLOR,
        ),

        title=dict(
            font=dict(
                size=19,
                color=TEXT_COLOR,
            ),
            x=0.02,
        ),

        paper_bgcolor="white",

        plot_bgcolor=background,

        xaxis=dict(
            showgrid=False,
            zeroline=False,
            title_font=dict(
                color=TEXT_COLOR,
                size=13,
            ),
            tickfont=dict(
                color=SLATE,
                size=12,
            ),
        ),

        yaxis=dict(
            showgrid=True,
            gridcolor=GRID_COLOR,
            zeroline=False,
            title_font=dict(
                color=TEXT_COLOR,
                size=13,
            ),
            tickfont=dict(
                color=SLATE,
                size=12,
            ),
        ),

        legend=dict(
            font=dict(
                color=TEXT_COLOR,
            )
        ),
    )

    return fig


# ============================================================
# TABS
# ============================================================

overview_tab, attrition_tab, compensation_tab, demographics_tab, employees_tab = st.tabs(
    [
        "📊 Overview",
        "🚪 Attrition",
        "💰 Compensation",
        "👤 Demographics",
        "📋 Employees",
    ]
)


# ============================================================
# OVERVIEW TAB
# ============================================================

with overview_tab:

    st.subheader("📊 Workforce Overview")


    # ========================================================
    # DEPARTMENT + JOB ROLE
    # ========================================================

    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # DEPARTMENT
    # --------------------------------------------------------

    with col1:

        if "Department" in filtered.columns:

            department_data = (
                filtered
                .groupby("Department")
                .size()
                .reset_index(
                    name="Employees"
                )
                .sort_values(
                    "Employees",
                    ascending=False,
                )
            )

            fig = px.bar(
                department_data,
                x="Department",
                y="Employees",
                text="Employees",
                title="Employees by Department",
            )

            fig.update_traces(
                marker_color=DARK_BLUE,
                marker_line_color=DARK_NAVY,
                marker_line_width=1,
                textposition="outside",
                textfont=dict(
                    color=TEXT_COLOR
                ),
            )

            fig = format_chart(fig)

            fig.update_layout(
                xaxis_title="Department",
                yaxis_title="Employees",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


    # --------------------------------------------------------
    # JOB ROLE
    # --------------------------------------------------------

    with col2:

        if "JobRole" in filtered.columns:

            role_data = (
                filtered
                .groupby("JobRole")
                .size()
                .reset_index(
                    name="Employees"
                )
                .sort_values(
                    "Employees",
                    ascending=True,
                )
            )

            fig = px.bar(
                role_data,
                x="Employees",
                y="JobRole",
                orientation="h",
                text="Employees",
                title="Employees by Job Role",
            )

            fig.update_traces(
                marker_color=SLATE,
                marker_line_color=DARK_NAVY,
                marker_line_width=1,
                textposition="outside",
                textfont=dict(
                    color=TEXT_COLOR
                ),
            )

            fig = format_chart(
                fig,
                height=480,
            )

            fig.update_layout(
                xaxis_title="Employees",
                yaxis_title="",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


    # ========================================================
    # AGE + TENURE
    # ========================================================

    st.subheader("👥 Workforce Distribution")

    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # AGE DISTRIBUTION
    # --------------------------------------------------------

    with col1:

        if "Age" in filtered.columns:

            age_bins = [
                0,
                20,
                25,
                30,
                35,
                40,
                45,
                50,
                55,
                60,
                100,
            ]

            age_labels = [
                "≤20",
                "21-25",
                "26-30",
                "31-35",
                "36-40",
                "41-45",
                "46-50",
                "51-55",
                "56-60",
                "61+",
            ]

            age_groups = pd.cut(
                filtered["Age"],
                bins=age_bins,
                labels=age_labels,
                include_lowest=True,
            )

            age_data = (
                age_groups
                .value_counts()
                .reindex(age_labels)
                .fillna(0)
                .astype(int)
                .reset_index()
            )

            age_data.columns = [
                "Age Group",
                "Employees",
            ]

            fig = px.bar(
                age_data,
                x="Age Group",
                y="Employees",
                text="Employees",
                title="Age Distribution",
            )

            fig.update_traces(
                marker_color=DARK_TEAL,
                marker_line_color="#0F3D4C",
                marker_line_width=1,
                textposition="outside",
                textfont=dict(
                    color=TEXT_COLOR
                ),
            )

            fig = format_chart(fig)

            fig.update_layout(
                xaxis_title="Age Group",
                yaxis_title="Employees",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


    # --------------------------------------------------------
    # TENURE DISTRIBUTION
    # --------------------------------------------------------

    with col2:

        if "YearsAtCompany" in filtered.columns:

            tenure_bins = [
                -1,
                2,
                5,
                10,
                15,
                20,
                25,
                30,
                35,
                100,
            ]

            tenure_labels = [
                "0-2",
                "3-5",
                "6-10",
                "11-15",
                "16-20",
                "21-25",
                "26-30",
                "31-35",
                "36+",
            ]

            tenure_groups = pd.cut(
                filtered["YearsAtCompany"],
                bins=tenure_bins,
                labels=tenure_labels,
            )

            tenure_data = (
                tenure_groups
                .value_counts()
                .reindex(tenure_labels)
                .fillna(0)
                .astype(int)
                .reset_index()
            )

            tenure_data.columns = [
                "Tenure Group",
                "Employees",
            ]

            fig = px.bar(
                tenure_data,
                x="Tenure Group",
                y="Employees",
                text="Employees",
                title="Tenure Distribution",
            )

            fig.update_traces(
                marker_color=DARK_PURPLE,
                marker_line_color="#382A50",
                marker_line_width=1,
                textposition="outside",
                textfont=dict(
                    color=TEXT_COLOR
                ),
            )

            fig = format_chart(fig)

            fig.update_layout(
                xaxis_title="Years at Company",
                yaxis_title="Employees",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


# ============================================================
# ATTRITION TAB
# ============================================================

with attrition_tab:

    st.subheader(
        "🚪 Employee Attrition Analysis"
    )


    if "Attrition" not in filtered.columns:

        st.warning(
            "The dataset does not contain "
            "an Attrition column."
        )

    else:

        col1, col2 = st.columns(2)


        # ----------------------------------------------------
        # ATTRITION SPLIT
        # ----------------------------------------------------

        with col1:

            attrition_data = (
                filtered["Attrition"]
                .value_counts()
                .reset_index()
            )

            attrition_data.columns = [
                "Attrition",
                "Employees",
            ]

            fig = px.pie(
                attrition_data,
                names="Attrition",
                values="Employees",
                hole=0.5,
                title="Employee Attrition Split",
            )

            fig.update_traces(
                marker=dict(
                    colors=[
                        DARK_BLUE,
                        "#9CA3AF",
                    ]
                )
            )

            fig = format_chart(fig)

            st.plotly_chart(
                fig,
                width="stretch",
            )


        # ----------------------------------------------------
        # DEPARTMENT ATTRITION
        # ----------------------------------------------------

        with col2:

            if "Department" in filtered.columns:

                department_attrition = (
                    filtered
                    .groupby("Department")
                    .agg(
                        Employees=(
                            "Attrition",
                            "size",
                        ),
                        Attrition=(
                            "Attrition",
                            lambda x:
                            (
                                x == "Yes"
                            ).sum(),
                        ),
                    )
                    .reset_index()
                )

                department_attrition[
                    "Attrition Rate"
                ] = (
                    department_attrition[
                        "Attrition"
                    ]
                    / department_attrition[
                        "Employees"
                    ]
                    * 100
                )

                department_attrition = (
                    department_attrition
                    .sort_values(
                        "Attrition Rate",
                        ascending=False,
                    )
                )

                fig = px.bar(
                    department_attrition,
                    x="Department",
                    y="Attrition Rate",
                    text=department_attrition[
                        "Attrition Rate"
                    ].round(1),
                    title="Attrition Rate by Department",
                )

                fig.update_traces(
                    marker_color=DARK_NAVY,
                    marker_line_color="#0F1F38",
                    marker_line_width=1,
                    textposition="outside",
                )

                fig = format_chart(fig)

                fig.update_layout(
                    xaxis_title="Department",
                    yaxis_title="Attrition Rate (%)",
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )


        # ====================================================
        # JOB ROLE + OVERTIME
        # ====================================================

        col1, col2 = st.columns(2)


        # ----------------------------------------------------
        # JOB ROLE
        # ----------------------------------------------------

        with col1:

            if "JobRole" in filtered.columns:

                role_attrition = (
                    filtered
                    .groupby("JobRole")
                    .agg(
                        Employees=(
                            "Attrition",
                            "size",
                        ),
                        Attrition=(
                            "Attrition",
                            lambda x:
                            (
                                x == "Yes"
                            ).sum(),
                        ),
                    )
                    .reset_index()
                )

                role_attrition[
                    "Attrition Rate"
                ] = (
                    role_attrition[
                        "Attrition"
                    ]
                    / role_attrition[
                        "Employees"
                    ]
                    * 100
                )

                role_attrition = (
                    role_attrition
                    .sort_values(
                        "Attrition Rate",
                        ascending=True,
                    )
                )

                fig = px.bar(
                    role_attrition,
                    x="Attrition Rate",
                    y="JobRole",
                    orientation="h",
                    text=role_attrition[
                        "Attrition Rate"
                    ].round(1),
                    title="Attrition Rate by Job Role",
                )

                fig.update_traces(
                    marker_color=SLATE,
                    marker_line_color=DARK_NAVY,
                    marker_line_width=1,
                    textposition="outside",
                )

                fig = format_chart(
                    fig,
                    height=500,
                )

                fig.update_layout(
                    xaxis_title="Attrition Rate (%)",
                    yaxis_title="",
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )


        # ----------------------------------------------------
        # OVERTIME
        # ----------------------------------------------------

        with col2:

            if "OverTime" in filtered.columns:

                overtime_attrition = (
                    filtered
                    .groupby("OverTime")
                    .agg(
                        Employees=(
                            "Attrition",
                            "size",
                        ),
                        Attrition=(
                            "Attrition",
                            lambda x:
                            (
                                x == "Yes"
                            ).sum(),
                        ),
                    )
                    .reset_index()
                )

                overtime_attrition[
                    "Attrition Rate"
                ] = (
                    overtime_attrition[
                        "Attrition"
                    ]
                    / overtime_attrition[
                        "Employees"
                    ]
                    * 100
                )

                fig = px.bar(
                    overtime_attrition,
                    x="OverTime",
                    y="Attrition Rate",
                    text=overtime_attrition[
                        "Attrition Rate"
                    ].round(1),
                    title="Attrition Rate by Overtime",
                )

                fig.update_traces(
                    marker_color=DARK_TEAL,
                    marker_line_color="#0F3D4C",
                    marker_line_width=1,
                    textposition="outside",
                )

                fig = format_chart(fig)

                fig.update_layout(
                    xaxis_title="Overtime",
                    yaxis_title="Attrition Rate (%)",
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )


        # ----------------------------------------------------
        # ATTRITION BY TENURE
        # ----------------------------------------------------

        if "YearsAtCompany" in filtered.columns:

            tenure_attrition = (
                filtered
                .groupby("YearsAtCompany")
                .agg(
                    Employees=(
                        "Attrition",
                        "size",
                    ),
                    Attrition=(
                        "Attrition",
                        lambda x:
                        (
                            x == "Yes"
                        ).sum(),
                    ),
                )
                .reset_index()
            )

            tenure_attrition[
                "Attrition Rate"
            ] = (
                tenure_attrition[
                    "Attrition"
                ]
                / tenure_attrition[
                    "Employees"
                ]
                * 100
            )

            fig = px.line(
                tenure_attrition,
                x="YearsAtCompany",
                y="Attrition Rate",
                markers=True,
                title="Attrition Rate by Years at Company",
            )

            fig.update_traces(
                line=dict(
                    color=DARK_NAVY,
                    width=3,
                ),
                marker=dict(
                    color=DARK_BLUE,
                    size=8,
                ),
            )

            fig = format_chart(fig)

            fig.update_layout(
                xaxis_title="Years at Company",
                yaxis_title="Attrition Rate (%)",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


# ============================================================
# COMPENSATION TAB
# ============================================================

with compensation_tab:

    st.subheader(
        "💰 Compensation Analysis"
    )


    if "MonthlyIncome" not in filtered.columns:

        st.warning(
            "MonthlyIncome column not found."
        )

    else:

        col1, col2 = st.columns(2)


        # ----------------------------------------------------
        # SALARY BY ROLE
        # ----------------------------------------------------

        with col1:

            if "JobRole" in filtered.columns:

                salary_role = (
                    filtered
                    .groupby("JobRole")[
                        "MonthlyIncome"
                    ]
                    .mean()
                    .reset_index()
                    .sort_values(
                        "MonthlyIncome",
                        ascending=True,
                    )
                )

                fig = px.bar(
                    salary_role,
                    x="MonthlyIncome",
                    y="JobRole",
                    orientation="h",
                    text=salary_role[
                        "MonthlyIncome"
                    ].round(0),
                    title=(
                        "Average Monthly Income "
                        "by Job Role"
                    ),
                )

                fig.update_traces(
                    marker_color=DARK_BLUE,
                    marker_line_color=DARK_NAVY,
                    marker_line_width=1,
                    texttemplate=(
                        "₹%{text:,.0f}"
                    ),
                    textposition="outside",
                )

                fig = format_chart(
                    fig,
                    height=500,
                )

                fig.update_layout(
                    xaxis_title=(
                        "Average Monthly Income (₹)"
                    ),
                    yaxis_title="",
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )


        # ----------------------------------------------------
        # SALARY BY JOB LEVEL
        # ----------------------------------------------------

        with col2:

            if "JobLevel" in filtered.columns:

                level_salary = (
                    filtered
                    .groupby("JobLevel")[
                        "MonthlyIncome"
                    ]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    level_salary,
                    x="JobLevel",
                    y="MonthlyIncome",
                    text=level_salary[
                        "MonthlyIncome"
                    ].round(0),
                    title="Average Income by Job Level",
                )

                fig.update_traces(
                    marker_color=DARK_PURPLE,
                    marker_line_color="#382A50",
                    marker_line_width=1,
                    texttemplate=(
                        "₹%{text:,.0f}"
                    ),
                    textposition="outside",
                )

                fig = format_chart(fig)

                fig.update_layout(
                    xaxis_title="Job Level",
                    yaxis_title=(
                        "Average Monthly Income (₹)"
                    ),
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )


        # ----------------------------------------------------
        # AGE VS INCOME
        # ----------------------------------------------------

        if {
            "Age",
            "MonthlyIncome",
        }.issubset(filtered.columns):

            hover_columns = [
                column
                for column in [
                    "JobRole",
                    "Department",
                    "YearsAtCompany",
                    "Attrition",
                ]
                if column in filtered.columns
            ]

            color_column = (
                "Attrition"
                if "Attrition"
                in filtered.columns
                else None
            )

            fig = px.scatter(
                filtered,
                x="Age",
                y="MonthlyIncome",
                color=color_column,
                hover_data=hover_columns,
                title="Age vs Monthly Income",
            )

            fig.update_traces(
                marker=dict(
                    size=8,
                    opacity=0.75,
                )
            )

            fig = format_chart(
                fig,
                height=500,
            )

            fig.update_layout(
                xaxis_title="Age",
                yaxis_title="Monthly Income (₹)",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


# ============================================================
# DEMOGRAPHICS TAB
# ============================================================

with demographics_tab:

    st.subheader(
        "👤 Employee Demographics"
    )


    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # GENDER
    # --------------------------------------------------------

    with col1:

        if "Gender" in filtered.columns:

            gender_data = (
                filtered["Gender"]
                .value_counts()
                .reset_index()
            )

            gender_data.columns = [
                "Gender",
                "Employees",
            ]

            fig = px.pie(
                gender_data,
                names="Gender",
                values="Employees",
                hole=0.45,
                title="Gender Distribution",
            )

            fig.update_traces(
                marker=dict(
                    colors=[
                        DARK_BLUE,
                        SLATE,
                    ]
                )
            )

            fig = format_chart(fig)

            st.plotly_chart(
                fig,
                width="stretch",
            )


    # --------------------------------------------------------
    # MARITAL STATUS
    # --------------------------------------------------------

    with col2:

        if "MaritalStatus" in filtered.columns:

            marital_data = (
                filtered["MaritalStatus"]
                .value_counts()
                .reset_index()
            )

            marital_data.columns = [
                "Marital Status",
                "Employees",
            ]

            fig = px.pie(
                marital_data,
                names="Marital Status",
                values="Employees",
                hole=0.45,
                title="Marital Status Distribution",
            )

            fig.update_traces(
                marker=dict(
                    colors=[
                        DARK_PURPLE,
                        DARK_BLUE,
                        SLATE,
                    ]
                )
            )

            fig = format_chart(fig)

            st.plotly_chart(
                fig,
                width="stretch",
            )


    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # EDUCATION
    # --------------------------------------------------------

    with col1:

        if "EducationField" in filtered.columns:

            education_data = (
                filtered["EducationField"]
                .value_counts()
                .reset_index()
            )

            education_data.columns = [
                "Education Field",
                "Employees",
            ]

            education_data = (
                education_data
                .sort_values(
                    "Employees",
                    ascending=True,
                )
            )

            fig = px.bar(
                education_data,
                x="Employees",
                y="Education Field",
                orientation="h",
                text="Employees",
                title="Employees by Education Field",
            )

            fig.update_traces(
                marker_color=DARK_TEAL,
                marker_line_color="#0F3D4C",
                marker_line_width=1,
                textposition="outside",
            )

            fig = format_chart(
                fig,
                height=450,
            )

            fig.update_layout(
                xaxis_title="Employees",
                yaxis_title="",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


    # --------------------------------------------------------
    # BUSINESS TRAVEL
    # --------------------------------------------------------

    with col2:

        if "BusinessTravel" in filtered.columns:

            travel_data = (
                filtered["BusinessTravel"]
                .value_counts()
                .reset_index()
            )

            travel_data.columns = [
                "Business Travel",
                "Employees",
            ]

            fig = px.bar(
                travel_data,
                x="Business Travel",
                y="Employees",
                text="Employees",
                title="Business Travel Frequency",
            )

            fig.update_traces(
                marker_color=DARK_BLUE,
                marker_line_color=DARK_NAVY,
                marker_line_width=1,
                textposition="outside",
            )

            fig = format_chart(
                fig,
                height=450,
            )

            fig.update_layout(
                xaxis_title="Business Travel",
                yaxis_title="Employees",
            )

            st.plotly_chart(
                fig,
                width="stretch",
            )


# ============================================================
# EMPLOYEES TAB
# ============================================================

with employees_tab:

    st.subheader(
        "📋 Employee Records"
    )


    # Search
    search = st.text_input(
        "🔎 Search employees",
        placeholder=(
            "Search by employee number, "
            "department, job role..."
        ),
    )


    employee_data = filtered.copy()


    if search:

        search_mask = (
            employee_data
            .astype(str)
            .apply(
                lambda column:
                column.str.contains(
                    search,
                    case=False,
                    na=False,
                )
            )
            .any(axis=1)
        )

        employee_data = (
            employee_data[
                search_mask
            ]
        )


    st.write(
        f"Showing **{len(employee_data):,}** employees"
    )


    st.dataframe(
        employee_data,
        width="stretch",
        height=500,
    )


    # Download
    csv_file = (
        employee_data
        .to_csv(index=False)
        .encode("utf-8")
    )


    st.download_button(
        label="⬇️ Download Filtered Data",
        data=csv_file,
        file_name="filtered_hr_data.csv",
        mime="text/csv",
        width="stretch",
    )


# ============================================================
# BUSINESS INSIGHTS
# ============================================================

st.divider()

st.subheader(
    "💡 Key Business Insights"
)


insights = []


# ------------------------------------------------------------
# Workforce
# ------------------------------------------------------------

if total_employees > 0:

    insights.append(
        f"Current filtered workforce contains "
        f"**{total_employees:,} employees**."
    )


# ------------------------------------------------------------
# Attrition
# ------------------------------------------------------------

if (
    "Attrition" in filtered.columns
    and total_employees > 0
):

    insights.append(
        f"Overall attrition rate is "
        f"**{attrition_rate:.1f}%**, "
        f"representing **{attrition_count:,} employees**."
    )


# ------------------------------------------------------------
# Department attrition
# ------------------------------------------------------------

if {
    "Department",
    "Attrition",
}.issubset(filtered.columns):

    department_analysis = (
        filtered
        .groupby("Department")
        .agg(
            Employees=(
                "Attrition",
                "size",
            ),
            Attrition=(
                "Attrition",
                lambda x:
                (
                    x == "Yes"
                ).sum(),
            ),
        )
    )

    department_analysis[
        "Rate"
    ] = (
        department_analysis[
            "Attrition"
        ]
        / department_analysis[
            "Employees"
        ]
        * 100
    )

    if not department_analysis.empty:

        highest_department = (
            department_analysis[
                "Rate"
            ].idxmax()
        )

        highest_rate = (
            department_analysis
            .loc[
                highest_department,
                "Rate",
            ]
        )

        insights.append(
            f"**{highest_department}** has the "
            f"highest department-level attrition "
            f"rate at **{highest_rate:.1f}%**."
        )


# ------------------------------------------------------------
# Overtime
# ------------------------------------------------------------

if {
    "OverTime",
    "Attrition",
}.issubset(filtered.columns):

    overtime_analysis = (
        filtered
        .groupby("OverTime")
        .agg(
            Employees=(
                "Attrition",
                "size",
            ),
            Attrition=(
                "Attrition",
                lambda x:
                (
                    x == "Yes"
                ).sum(),
            ),
        )
    )

    overtime_analysis[
        "Rate"
    ] = (
        overtime_analysis[
            "Attrition"
        ]
        / overtime_analysis[
            "Employees"
        ]
        * 100
    )

    if not overtime_analysis.empty:

        highest_overtime = (
            overtime_analysis[
                "Rate"
            ].idxmax()
        )

        highest_overtime_rate = (
            overtime_analysis
            .loc[
                highest_overtime,
                "Rate",
            ]
        )

        insights.append(
            f"Employees with **{highest_overtime} overtime** "
            f"have the highest attrition rate among "
            f"overtime groups at "
            f"**{highest_overtime_rate:.1f}%**."
        )


# ------------------------------------------------------------
# Highest paying role
# ------------------------------------------------------------

if {
    "JobRole",
    "MonthlyIncome",
}.issubset(filtered.columns):

    salary_analysis = (
        filtered
        .groupby("JobRole")[
            "MonthlyIncome"
        ]
        .mean()
    )

    if not salary_analysis.empty:

        highest_paid_role = (
            salary_analysis
            .idxmax()
        )

        highest_salary = (
            salary_analysis
            .max()
        )

        insights.append(
            f"**{highest_paid_role}** has the "
            f"highest average monthly income at "
            f"**₹{highest_salary:,.0f}**."
        )


# ------------------------------------------------------------
# Display insights
# ------------------------------------------------------------

for insight in insights:

    st.info(insight)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "HR Analytics Dashboard • "
    "Built with Python, Pandas, Plotly and Streamlit"
)