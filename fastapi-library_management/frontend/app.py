

import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
        page_title="Library Management System",
        page_icon="📚",
        layout="wide"
)

st.title("📚 Library Management System")
st.write("Manage books, members, borrowing and returns.")

# Function to communicate with FastAPI
def api_request(method, endpoint, data=None):
        try:
            response = requests.request(
                method,
                f"{API_URL}{endpoint}",
                json=data,
                timeout=10
            )

            if response.ok:
                if not response.text.strip():
                    return {"message": "Operation successful"}
                return response.json()

            try:
                error = response.json().get("detail", response.text)
            except ValueError:
                error = response.text

            st.error(f"Error {response.status_code}: {error}")
            return None

        except requests.exceptions.RequestException:
            st.error(
                "Cannot connect to FastAPI. "
                "Start the backend using: uvicorn main:app --reload"
            )
            return None


def display_data(data):
        if data is None:
            return

        if isinstance(data, dict):
            for key in ("books", "members", "records", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
            else:
                data = [data]

        if isinstance(data, list):
            if data:
                st.dataframe(
                    pd.json_normalize(data),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No records found.")
        else:
            st.json(data)


    # Navigation tabs
books_tab, members_tab, borrow_tab, records_tab = st.tabs([
        "📖 Books",
        "👥 Members",
        "🔄 Borrow / Return",
        "📋 Borrow Records"
])


    # ---------------- BOOKS ----------------
with books_tab:
        st.header("Book Management")

        if st.button("View All Books"):
            result = api_request("GET", "/books/")
            display_data(result)

        st.subheader("Add Book")

        with st.form("add_book"):
            title = st.text_input("Book Title")
            author = st.text_input("Author")
            total_copies = st.number_input(
                "Total Copies", min_value=1, value=1, step=1
            )
            add = st.form_submit_button("Add Book")

        if add:
            if not title.strip() or not author.strip():
                st.warning("Please enter the title and author.")
            else:
                result = api_request(
                    "POST",
                    "/books/",
                    {
                        "title": title.strip(),
                        "author": author.strip(),
                        "total_copies": int(total_copies)
                    }
                )
                if result is not None:
                    st.success("Book added successfully!")
                    st.json(result)

        st.divider()
        st.subheader("Get Book by ID")

        book_id = st.number_input(
            "Enter Book ID", min_value=1, value=1, step=1,
            key="get_book_id"
        )

        if st.button("Find Book"):
            result = api_request("GET", f"/books/{int(book_id)}")
            if result is not None:
                st.json(result)

        st.divider()
        st.subheader("Update Book")

        with st.form("update_book"):
            update_id = st.number_input(
                "Book ID to Update", min_value=1, value=1, step=1
            )
            new_title = st.text_input("New Title")
            new_author = st.text_input("New Author")
            new_copies = st.number_input(
                "New Total Copies", min_value=1, value=1, step=1
            )
            update = st.form_submit_button("Update Book")

        if update:
            if not new_title.strip() or not new_author.strip():
                st.warning("Please enter the new title and author.")
            else:
                result = api_request(
                    "PUT",
                    f"/books/{int(update_id)}",
                    {
                        "title": new_title.strip(),
                        "author": new_author.strip(),
                        "total_copies": int(new_copies)
                    }
                )
                if result is not None:
                    st.success("Book updated successfully!")
                    st.json(result)

        st.divider()
        st.subheader("Delete Book")

        delete_id = st.number_input(
            "Book ID to Delete", min_value=1, value=1, step=1,
            key="delete_book_id"
        )

        confirm_delete = st.checkbox("Confirm book deletion")

        if st.button("Delete Book"):
            if not confirm_delete:
                st.warning("Please confirm before deleting.")
            else:
                result = api_request("DELETE", f"/books/{int(delete_id)}")
                if result is not None:
                    st.success("Delete request completed.")
                    st.json(result)


    # ---------------- MEMBERS ----------------
with members_tab:
        st.header("Member Management")

        if st.button("View All Members"):
            result = api_request("GET", "/members/")
            display_data(result)

        st.subheader("Register Member")

        with st.form("add_member"):
            name = st.text_input("Member Name")
            email = st.text_input("Email Address")
            register = st.form_submit_button("Register Member")

        if register:
            if not name.strip() or not email.strip():
                st.warning("Please enter both name and email.")
            else:
                result = api_request(
                    "POST",
                    "/members/",
                    {
                        "name": name.strip(),
                        "email": email.strip()
                    }
                )
                if result is not None:
                    st.success("Member registered successfully!")
                    st.json(result)

        st.divider()
        st.subheader("Find Member")

        member_id = st.number_input(
            "Enter Member ID", min_value=1, value=1, step=1
        )

        if st.button("Find Member"):
            result = api_request("GET", f"/members/{int(member_id)}")
            if result is not None:
                st.json(result)


    # ---------------- BORROW / RETURN ----------------
with borrow_tab:
        st.header("Borrow and Return Books")

        st.subheader("Borrow a Book")

        with st.form("borrow_book"):
            borrow_book_id = st.number_input(
                "Book ID", min_value=1, value=1, step=1
            )
            borrow_member_id = st.number_input(
                "Member ID", min_value=1, value=1, step=1
            )
            borrow = st.form_submit_button("Borrow Book")

        if borrow:
            result = api_request(
                "POST",
                "/borrow",
                {
                    "book_id": int(borrow_book_id),
                    "member_id": int(borrow_member_id)
                }
            )
            if result is not None:
                st.success("Borrow request completed!")
                st.json(result)

        st.divider()
        st.subheader("Return a Book")

        st.caption("Enter the borrow record ID, not the book ID.")

        return_id = st.number_input(
            "Borrow Record ID", min_value=1, value=1, step=1
        )

        if st.button("Return Book"):
            result = api_request("POST", f"/return/{int(return_id)}")
            if result is not None:
                st.success("Return request completed!")
                st.json(result)


    # ---------------- BORROW RECORDS ----------------
with records_tab:
        st.header("Borrowing Records")

        if st.button("View Borrowing Records"):
            result = api_request("GET", "/borrow-records")
            display_data(result)

        st.caption(
            "Records show borrowing details and status returned by your API."
        )

st.sidebar.title("📚 Library System")
st.sidebar.write("FastAPI + Streamlit")
st.sidebar.link_button(
        "Open API Documentation",
        f"{API_URL}/docs"
)






