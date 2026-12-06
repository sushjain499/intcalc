import calendar
from datetime import date
import streamlit as st


def calculate_date_diff(start_date: date, end_date: date) -> tuple[int, int, int, int]:
    """Return (years, months, days, total_days) between start_date and end_date."""
    if end_date < start_date:
        start_date, end_date = end_date, start_date

    total_days = (end_date - start_date).days

    years = end_date.year - start_date.year
    months = end_date.month - start_date.month
    days = end_date.day - start_date.day

    if days < 0:
        months -= 1
        prev_month = end_date.month - 1 if end_date.month > 1 else 12
        prev_year = end_date.year if end_date.month > 1 else end_date.year - 1
        days += calendar.monthrange(prev_year, prev_month)[1]

    if months < 0:
        years -= 1
        months += 12

    return years, months, days, total_days


def calculate_interest(
    principal: float,
    rate: float,
    rate_basis: str,
    interest_type: str,
    compounding: str,
    years: int,
    months: int,
    days: int,
    total_days: int,
) -> tuple[float, float]:
    """Calculate (total_interest, total_amount) for the given duration."""
    if principal <= 0 or rate <= 0 or total_days <= 0:
        return 0.0, principal

    # Convert rate to annual percentage if given per month
    annual_rate = rate * 12.0 if rate_basis == "Per Month (% p.m.)" else rate
    r = annual_rate / 100.0

    # Time in years using exact calendar months + remaining days (30-day month convention for partial month)
    # or exact total_days / 365. Using total_days / 365 is standard for daily precision.
    time_in_years = total_days / 365.0

    if interest_type == "Simple Interest":
        interest = principal * r * time_in_years
    else:
        freq_map = {
            "Yearly": 1,
            "Half-Yearly": 2,
            "Quarterly": 4,
            "Monthly": 12,
        }
        n = freq_map.get(compounding, 1)
        total_amount = principal * ((1 + r / n) ** (n * time_in_years))
        interest = total_amount - principal

    return interest, principal + interest


def main() -> None:
    st.set_page_config(
        page_title="Date & Interest Calculator",
        page_icon="🧮",
        layout="centered",
    )

    st.title("🧮 Date Difference & Interest Calculator")
    st.caption("Calculate exact date differences and loan interest with ease.")

    tab1, tab2 = st.tabs(["📅 Days Calculator", "💰 Interest Calculator"])

    with tab1:
        st.subheader("Date Difference Calculator")
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=date(2025, 1, 1), key="days_start")
        with col2:
            end_date = st.date_input("End Date", value=date.today(), key="days_end")

        include_end = st.checkbox("Include end date (+1 day)", value=False)

        if end_date < start_date:
            st.warning("End Date is earlier than Start Date. Showing absolute difference.")

        years, months, days, total_days = calculate_date_diff(start_date, end_date)
        if include_end:
            total_days += 1

        total_months = years * 12 + months
        weeks, rem_days = divmod(total_days, 7)

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Days", f"{total_days:,}")
        m2.metric("Total Months (+ Days)", f"{total_months}m {days}d")
        m3.metric("Total Weeks", f"{weeks}w {rem_days}d")

        st.success(
            f"**Exact Duration:** {years} year(s), {months} month(s), {days} day(s)"
            + (" *(inclusive of end date)*" if include_end else "")
        )

    with tab2:
        st.subheader("Loan Interest Calculator")

        c1, c2 = st.columns(2)
        with c1:
            principal = st.number_input(
                "Loan Amount (Principal)",
                min_value=0.0,
                value=10000.0,
                step=500.0,
                format="%.2f",
            )
            loan_date = st.date_input("Loan Date", value=date(2025, 1, 1), key="loan_start")
        with c2:
            rate = st.number_input(
                "Interest Rate (%)",
                min_value=0.0,
                value=12.0,
                step=0.5,
                format="%.2f",
            )
            calc_date = st.date_input("Calculation Date", value=date.today(), key="loan_end")

        o1, o2 = st.columns(2)
        with o1:
            rate_basis = st.selectbox(
                "Rate Basis",
                ["Per Annum (% p.a.)", "Per Month (% p.m.)"],
            )
        with o2:
            interest_type = st.selectbox(
                "Interest Type",
                ["Simple Interest", "Compound Interest"],
            )

        compounding = "Yearly"
        if interest_type == "Compound Interest":
            compounding = st.selectbox(
                "Compounding Frequency",
                ["Yearly", "Half-Yearly", "Quarterly", "Monthly"],
            )

        if calc_date < loan_date:
            st.error("Calculation Date must be on or after the Loan Date.")
        else:
            years, months, days, total_days = calculate_date_diff(loan_date, calc_date)
            total_months = years * 12 + months
            total_interest, total_amount = calculate_interest(
                principal=principal,
                rate=rate,
                rate_basis=rate_basis,
                interest_type=interest_type,
                compounding=compounding,
                years=years,
                months=months,
                days=days,
                total_days=total_days,
            )

            st.divider()
            r1, r2, r3 = st.columns(3)
            r1.metric("Duration", f"{total_months}m {days}d")
            r2.metric("Total Interest", f"{total_interest:,.2f}")
            r3.metric("Total Amount", f"{total_amount:,.2f}")

            with st.expander("Calculation Summary", expanded=True):
                st.write(f"- **Principal Amount:** {principal:,.2f}")
                st.write(f"- **Exact Period:** {years} year(s), {months} month(s), {days} day(s) ({total_days:,} total days)")
                st.write(f"- **Rate:** {rate:.2f}% ({rate_basis})")
                st.write(f"- **Interest Type:** {interest_type}" + (f" ({compounding})" if interest_type == "Compound Interest" else ""))
                st.write(f"- **Total Interest:** {total_interest:,.2f}")
                st.write(f"- **Total Payable Amount:** {total_amount:,.2f}")


if __name__ == "__main__":
    main()
