import streamlit as st
import pandas as pd
import os
from PIL import Image

# App config
st.set_page_config(page_title="Smart Attendance System", layout="wide")
st.title("🎓 Smart Attendance System")

# Sidebar navigation
st.sidebar.title("Navigation")
menu = st.sidebar.radio("Go to", ["Home", "Register Student", "Attendance","Reports"])

# Ensure folders exist
os.makedirs("data", exist_ok=True)
os.makedirs("images/students", exist_ok=True)

csv_file = "data/students.csv"

# Home Page
if menu == "Home":
    st.header("🏠 Home")
    st.write("Welcome to the Smart Attendance System")

# Register Student Page
elif menu == "Register Student":
    st.header("📝 Student Registration")

    with st.form("registration_form"):
        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        course = st.text_input("Course")
        photo = st.file_uploader("Upload Student Photo", type=["jpg", "png", "jpeg"])

        submit = st.form_submit_button("Register Student")

    if submit:
        # Data validation
        if roll_no == "" or name == "" or course == "" or photo is None:
            st.error("⚠️ All fields are required!")
        else:
            # Save image
            image = Image.open(photo)
            image_path = f"images/students/{roll_no}.jpg"
            image.save(image_path)

            # Create or load CSV
            if os.path.exists(csv_file):
                df = pd.read_csv(csv_file)
            else:
                df = pd.DataFrame(columns=["Roll No", "Name", "Course", "Image Path"])

            # Check duplicate roll number
            if roll_no in df["Roll No"].astype(str).values:
                st.error("❌ Roll number already exists!")
            else:
                new_data = {
                    "Roll No": roll_no,
                    "Name": name,
                    "Course": course,
                    "Image Path": image_path
                }
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                df.to_csv(csv_file, index=False)

                st.success("✅ Student registered successfully!")
                st.image(image, width=150)

# Attendance Page (Placeholder)
elif menu == "Attendance":
    st.header("📸 Mark Attendance")

    # File paths
    students_file = "data/students.csv"
    attendance_file = "data/attendance.csv"

    # Check if students exist
    if not os.path.exists(students_file):
        st.error("No registered students found!")
    else:
        students_df = pd.read_csv(students_file)

        # Select student (temporary manual selection)
        roll_no = st.selectbox(
            "Select Roll Number",
            students_df["Roll No"].astype(str)
        )

        # Camera input
        captured_image = st.camera_input("Take a photo")

        if captured_image is not None:
            st.image(captured_image, width=200)

            if st.button("Mark Attendance"):
                from datetime import datetime

                now = datetime.now()
                date = now.strftime("%Y-%m-%d")
                time = now.strftime("%H:%M:%S")

                # Create attendance file if not exists
                if os.path.exists(attendance_file):
                    attendance_df = pd.read_csv(attendance_file)
                else:
                    attendance_df = pd.DataFrame(
                        columns=["Roll No", "Date", "Time"]
                    )

                # Prevent duplicate attendance for same day
                already_marked = (
                    (attendance_df["Roll No"].astype(str) == roll_no) &
                    (attendance_df["Date"] == date)
                ).any()

                if already_marked:
                    st.warning("⚠️ Attendance already marked for today!")
                else:
                    new_entry = {
                        "Roll No": roll_no,
                        "Date": date,
                        "Time": time
                    }
                    attendance_df = pd.concat(
                        [attendance_df, pd.DataFrame([new_entry])],
                        ignore_index=True
                    )
                    attendance_df.to_csv(attendance_file, index=False)

                    st.success("✅ Attendance marked successfully!")

elif menu == "Reports":
    st.header("📄 Attendance Reports")

    attendance_file = "data/attendance.csv"

    if not os.path.exists(attendance_file):
        st.warning("No attendance records found!")
    else:
        df = pd.read_csv(attendance_file)

        # Show full attendance
        st.subheader("📊 All Attendance Records")
        st.dataframe(df)

        # Date filter
        st.subheader("📅 Filter by Date")
        selected_date = st.date_input("Select date")

        filtered_df = df[df["Date"] == selected_date.strftime("%Y-%m-%d")]

        if filtered_df.empty:
            st.info("No records found for selected date.")
        else:
            st.dataframe(filtered_df)

            # Download button
            csv_data = filtered_df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name=f"attendance_{selected_date}.csv",
                mime="text/csv"
            )
