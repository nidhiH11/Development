
import requests
import pandas as pd
import streamlit as st
from datetime import date

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="HR Attendance System",
    page_icon="📊",
    layout="wide"
)


def api_request(method, endpoint, **kwargs):
    try:
        response = requests.request(
            method, f"{API_URL}{endpoint}", timeout=5, **kwargs
        )
        if response.ok:
            return response.json()
        try:
            message = response.json().get("detail", response.text)
        except ValueError:
            message = response.text
        st.error(f"API error ({response.status_code}): {message}")
    except requests.RequestException:
        st.error("Backend is not reachable. Start FastAPI first.")
    return None


def show_table(data):
    if data:
        st.dataframe(pd.DataFrame(data), use_container_width=True)
    else:
        st.info("No records found.")


# ---------- SIDEBAR ----------
st.sidebar.title("🏢 HR Management")
st.sidebar.caption("Attendance & Leave Management")

if api_request("GET", "/health"):
    st.sidebar.success("Backend: Connected")
else:
    st.sidebar.error("Backend: Disconnected")

page = st.sidebar.selectbox(
    "Navigation",
    [
        "Dashboard",
        "Employees",
        "Attendance",
        "Leave Management",
        "HR Reports",
        "API Information"
    ]
)

st.sidebar.divider()
st.sidebar.caption("FastAPI + PostgreSQL + Streamlit")


# ---------- DASHBOARD ----------
if page == "Dashboard":
    st.title("📊 HR Dashboard")
    st.write("Employee attendance and leave overview")

    data = api_request("GET", "/dashboard/")

    if data:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Active Employees", data["total_employees"])
        c2.metric("Present Today", data["present_today"])
        c3.metric("On Leave", data["on_leave_today"])
        c4.metric("Pending Requests", data["pending_leave_requests"])

        st.subheader("Attendance Overview")
        st.progress(min(data["attendance_rate"] / 100, 1.0))
        st.write(f"Attendance rate: {data['attendance_rate']}%")
        st.caption(f"Date: {data['date']}")
        st.info(
            f"Estimated absent employees: {data['absent_estimate']}"
        )

    if st.button("Refresh Dashboard"):
        st.rerun()


# ---------- EMPLOYEES ----------
elif page == "Employees":
    st.title("👥 Employee Management")

    with st.expander("➕ Add New Employee", expanded=True):
        with st.form("employee_form"):
            code = st.text_input("Employee Code")
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            department = st.text_input("Department")
            designation = st.text_input("Designation")
            joining = st.date_input("Joining Date", value=date.today())
            balance = st.number_input(
                "Annual Leave Balance", min_value=0, max_value=60, value=12
            )

            submitted = st.form_submit_button("Add Employee")

            if submitted:
                if not all([code, name, email, department, designation]):
                    st.warning("Please complete every field.")
                else:
                    payload = {
                        "employee_code": code,
                        "full_name": name,
                        "email": email,
                        "department": department,
                        "designation": designation,
                        "joining_date": str(joining),
                        "annual_leave_balance": balance
                    }
                    result = api_request(
                        "POST", "/employees/", json=payload
                    )
                    if result:
                        st.success("Employee created successfully.")
                        st.rerun()

    st.subheader("Employee Directory")
    active_only = st.checkbox("Show active employees only", value=True)
    employees = api_request(
        "GET", "/employees/",
        params={"active_only": str(active_only).lower()}
    )

    if employees:
        show_table(employees)

        st.subheader("Update Employee")
        selected_id = st.selectbox(
            "Select employee ID",
            [e["id"] for e in employees]
        )
        selected = next(e for e in employees if e["id"] == selected_id)

        with st.form("update_employee_form"):
            new_name = st.text_input(
                "Full Name", value=selected["full_name"]
            )
            new_department = st.text_input(
                "Department", value=selected["department"]
            )
            new_designation = st.text_input(
                "Designation", value=selected["designation"]
            )
            new_status = st.selectbox(
                "Status", ["active", "inactive"],
                index=0 if selected["is_active"] == "active" else 1
            )

            update = st.form_submit_button("Save Changes")

            if update:
                result = api_request(
                    "PATCH", f"/employees/{selected_id}",
                    json={
                        "full_name": new_name,
                        "department": new_department,
                        "designation": new_designation,
                        "is_active": new_status
                    }
                )
                if result:
                    st.success("Employee updated.")
                    st.rerun()


# ---------- ATTENDANCE ----------
elif page == "Attendance":
    st.title("🕒 Attendance Management")

    employees = api_request(
        "GET", "/employees/", params={"active_only": "true"}
    )

    if employees:
        employee_map = {
            f'{e["employee_code"]} - {e["full_name"]} (ID {e["id"]})': e["id"]
            for e in employees
        }
        selected = st.selectbox(
            "Select Employee", list(employee_map.keys())
        )
        employee_id = employee_map[selected]

        left, right = st.columns(2)

        with left:
            if st.button("✅ Check In", use_container_width=True):
                result = api_request(
                    "POST", f"/attendance/check-in/{employee_id}"
                )
                if result:
                    st.success(result["message"])
                    st.rerun()

        with right:
            if st.button("🏁 Check Out", use_container_width=True):
                result = api_request(
                    "POST", f"/attendance/check-out/{employee_id}"
                )
                if result:
                    st.success(result["message"])
                    st.metric(
                        "Working Hours", result["working_hours"]
                    )
                    st.rerun()

    st.subheader("Attendance Records")
    start = st.date_input("Start Date", value=date.today(), key="att_start")
    end = st.date_input("End Date", value=date.today(), key="att_end")

    if start <= end:
        records = api_request(
            "GET", "/attendance/",
            params={
                "start_date": str(start),
                "end_date": str(end)
            }
        )
        if records:
            show_table(records)
        elif records == []:
            st.info("No attendance records for these dates.")
    else:
        st.warning("End date must be on or after start date.")


# ---------- LEAVE MANAGEMENT ----------
elif page == "Leave Management":
    st.title("🏖️ Leave Management")

    employees = api_request(
        "GET", "/employees/", params={"active_only": "true"}
    )

    if employees:
        employee_map = {
            f'{e["full_name"]} (ID {e["id"]})': e["id"]
            for e in employees
        }

        st.subheader("Submit Leave Request")

        with st.form("leave_form"):
            selected = st.selectbox(
                "Employee", list(employee_map.keys())
            )
            leave_type = st.selectbox(
                "Leave Type", ["casual", "sick", "earned", "unpaid"]
            )
            start = st.date_input(
                "Leave Start Date", value=date.today()
            )
            end = st.date_input(
                "Leave End Date", value=date.today()
            )
            reason = st.text_area("Reason")
            submitted = st.form_submit_button("Submit Request")

            if submitted:
                if end < start or start < date.today():
                    st.error("Please choose a valid future date range.")
                elif not reason.strip():
                    st.error("Please enter a reason.")
                else:
                    result = api_request(
                        "POST", "/leaves/",
                        json={
                            "employee_id": employee_map[selected],
                            "leave_type": leave_type,
                            "start_date": str(start),
                            "end_date": str(end),
                            "reason": reason
                        }
                    )
                    if result:
                        st.success("Leave request submitted.")
                        st.rerun()

    st.divider()
    st.subheader("Review Leave Requests")

    status_filter = st.selectbox(
        "Filter by Status",
        ["all", "pending", "approved", "rejected"]
    )
    params = {} if status_filter == "all" else {"status": status_filter}
    leaves = api_request("GET", "/leaves/", params=params)

    if leaves:
        show_table(leaves)
        pending = [item for item in leaves if item["status"] == "pending"]

        if pending:
            selected_leave = st.selectbox(
                "Select Request ID",
                [item["id"] for item in pending]
            )
            decision = st.radio(
                "Decision", ["approved", "rejected"], horizontal=True
            )
            comment = st.text_input("Reviewer Comment")

            if st.button("Submit Review"):
                result = api_request(
                    "PATCH", f"/leaves/{selected_leave}/review",
                    json={
                        "decision": decision,
                        "reviewer_comment": comment
                    }
                )
                if result:
                    st.success(f"Leave request {decision}.")
                    st.rerun()
        else:
            st.info("No pending requests in this view.")
    elif leaves == []:
        st.info("No leave requests found.")


# ---------- HR REPORTS ----------
elif page == "HR Reports":
    st.title("📈 HR Reports")

    start = st.date_input(
        "Report Start Date", value=date.today(), key="report_start"
    )
    end = st.date_input(
        "Report End Date", value=date.today(), key="report_end"
    )

    if start <= end:
        records = api_request(
            "GET", "/attendance/",
            params={
                "start_date": str(start),
                "end_date": str(end)
            }
        )

        if records:
            df = pd.DataFrame(records)
            show_table(records)

            completed = df["working_hours"].dropna()
            if not completed.empty:
                st.metric(
                    "Average Completed Work Hours",
                    round(completed.mean(), 2)
                )

            st.download_button(
                "⬇️ Download Attendance CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="attendance_report.csv",
                mime="text/csv"
            )
        elif records == []:
            st.info("No attendance data for this period.")
    else:
        st.warning("End date must be on or after start date.")

    st.subheader("Leave Summary")
    leave_records = api_request("GET", "/leaves/")

    if leave_records:
        leave_df = pd.DataFrame(leave_records)
        summary = (
            leave_df.groupby(["leave_type", "status"])
            .size()
            .reset_index(name="request_count")
        )
        show_table(summary.to_dict("records"))

        st.download_button(
            "⬇️ Download Leave CSV",
            data=leave_df.to_csv(index=False).encode("utf-8"),
            file_name="leave_report.csv",
            mime="text/csv"
        )


# ---------- API INFORMATION ----------
elif page == "API Information":
    st.title("🔌 Backend Connectivity")

    st.write("Backend URL:", API_URL)
    health = api_request("GET", "/health")

    if health:
        st.success("FastAPI is responding and the database connection works.")
        st.json(health)
    else:
        st.error("Unable to verify backend or database connectivity.")

    st.markdown(
        f"[Open FastAPI Swagger Documentation]({API_URL}/docs)"
    )

    st.subheader("Technology Stack")
    st.write("- Frontend: Streamlit")
    st.write("- Backend: FastAPI REST API")
    st.write("- Database: PostgreSQL")
    st.write("- ORM: SQLAlchemy")
    st.write("- Data processing: Pandas")
