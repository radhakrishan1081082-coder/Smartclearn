import streamlit as st
import pandas as pd
import hashlib
import os
# Duplicate File Detection Function
def calculate_file_hash(file_path):
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()
def find_duplicates(folder_path):
    hash_map = {}
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            path = os.path.join(root, file)
            try:
                file_hash = calculate_file_hash(path)
                if file_hash in hash_map:
                    hash_map[file_hash].append(path)
                else:
                    hash_map[file_hash] = [path]
            except Exception:
                continue
    return {
        h: paths for h, paths in hash_map.items()
        if len(paths) > 1
    }
# Page setings
st.set_page_config(
    page_title="SMARTCLEAN",
    page_icon="🧹",
    layout="wide"
)
# Initialize session state
if "duplicate_files" not in st.session_state:
    st.session_state.duplicate_files = []

if "scanned_files" not in st.session_state:
    st.session_state.scanned_files = []

if "total_files" not in st.session_state:
    st.session_state.total_files = 0

# Initialize session state
if "files" not in st.session_state:
    st.session_state.files = []

# Website title
st.title("🧹 SMARTCLEAN")
st.subheader("AI-Powered Digital Clutter Cleaner")

st.write(
    "Welcome! Organize your digital files "
    "and identify unnecessary files easily."
)

# Sidebar
st.sidebar.title("SMARTCLEAN MENU")

page = st.sidebar.radio(
    "Select Page",
    ["Home", "Upload Files", "File Analysis", "Reports"]
)

files = st.session_state.files

# Calculate statistics
total_files = len(files)
total_size = sum(f["size"] for f in files)
duplicate_count = sum(
    1 for f in files
    if f["name"].lower() in [
        x["name"].lower() for x in files[:files.index(f)]
    ]
)
storage_mb = total_size / (1024 * 1024)

# Home page
if page == "Home":

    st.header("📊 Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Files", total_files)
    col2.metric("Duplicate Files", len(st.session_state.duplicate_files))
    col3.metric("Storage Used", f"{storage_mb:.2f} MB")

    st.info("Welcome to your SMARTCLEAN dashboard!")

# Upload page
elif page == "Upload Files":

    st.header("📁 Upload Your Files")

    uploaded_files = st.file_uploader(
        "Choose your files",
        type=["pdf", "docx", "txt", "jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if st.button("Analyze Uploaded Files"):
        if uploaded_files:
            st.session_state.files = [
                {
                    "name": file.name,
                    "size": file.size,
                    "type": file.type or "Unknown"
                }
                for file in uploaded_files
            ]
            st.success("Files analyzed and added successfully!")
        else:
            st.warning("Please upload files first.")

# File Analysis page
elif page == "File Analysis":

    st.header("🔍 File Analysis")

    if files:
        df = pd.DataFrame(files)

        df["Size (KB)"] = (
            df["size"] / 1024
        ).round(2)

        st.dataframe(
            df[["name", "type", "Size (KB)"]],
            use_container_width=True
        )

        st.subheader("Duplicate File Names")

        duplicates = df[
            df["name"].duplicated(keep=False)
        ]

        if not duplicates.empty:
            st.warning("Duplicate file names found!")
            st.dataframe(duplicates)
        else:
            st.success("No duplicate file names found.")

        st.subheader("File Type Summary")

        st.bar_chart(df["type"].value_counts())

    else:
        st.info("Please upload files to see the analysis.")

# Reports page
elif page == "Reports":

    st.header("📈 Storage Reports")

    if files:
        report = pd.DataFrame(files)

        report["Size (KB)"] = (
            report["size"] / 1024
        ).round(2)

        st.metric("Total Files", total_files)
        st.metric("Total Storage", f"{storage_mb:.2f} MB")

        st.bar_chart(
            report.groupby("type")["size"].sum()
        )

        st.download_button(
            "Download CSV Report",
            data=report.to_csv(index=False),
            file_name="smartclean_report.csv",
            mime="text/csv"
        )

    else:
        st.info("Upload files to generate your report.")

# DUPLICATE FILE DETECTION SECTION

st.header("🔍 Duplicate File Detection")

st.write("Find identical files in your computer.")

folder_path = st.text_input(
    "Enter folder path",
    placeholder=r"C:\Users\Home\Downloads"
)

if st.button("🔎 Scan for Duplicates"):

    if folder_path and os.path.isdir(folder_path):

        duplicates = find_duplicates(folder_path)
        st.session_state.duplicate_files = [
    path for paths in duplicates.values() for path in paths
]

        if duplicates:
            st.success("Duplicate files found!")

            for file_hash, paths in duplicates.items():
                st.subheader("📁 Duplicate Group")

                for path in paths:
                    st.write("📄", path)

        else:
            st.info("No duplicate files found.")

    else:
        st.error("Please enter a valid folder path.")
