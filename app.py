import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import csv

st.set_page_config(page_title="Smart Campus System", page_icon="🎓", layout="wide")
st.title("🎓 Smart Campus Information System")
st.caption("Dayananda Sagar College of Engineering")

# Persistence files
RECORDS_FILE = "student_records.txt"
CSV_FILE = "student_data.csv"

def parse_numeric(value, default=0):
    if value is None or value == "":
        return default
    try:
        if "." in value:
            return float(value)
        return int(value)
    except Exception:
        try:
            return float(value)
        except Exception:
            return default


def save_data():
    # Persist students as CSV (primary storage)
    try:
        students = st.session_state.get("students", [])
        if students:
            fieldset = set()
            for s in students:
                fieldset.update(s.keys())
            fieldnames = [k for k in ["id", "name", "age"] if k in fieldset] + \
                sorted([k for k in fieldset if k not in {"id", "name", "age"}])
            with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for s in students:
                    writer.writerow({k: s.get(k, "") for k in fieldnames})
    except Exception as e:
        st.warning(f"Failed to export CSV: {e}")


def load_data():
    # Load students from CSV if available
    if os.path.exists(CSV_FILE):
        try:
            students = []
            with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    parsed = {}
                    for key, val in row.items():
                        if key in {"id", "name"}:
                            parsed[key] = val or ""
                        elif key == "age":
                            parsed[key] = parse_numeric(val, default=None)
                        else:
                            parsed[key] = parse_numeric(val, default=0)
                    students.append(parsed)
            if students:
                st.session_state.students = students
        except Exception as e:
            st.warning(f"Failed to load CSV data: {e}")

# Load persisted data (if any)
load_data()
# ── Shared student data ────────────────────────────────────────────────
if "students" not in st.session_state:
    st.session_state.students = [
        {"id": "S101", "name": "Priya",  "age": 20, "math": 88, "science": 92, "english": 79},
        {"id": "S102", "name": "Rahul",  "age": 21, "math": 72, "science": 68, "english": 85},
        {"id": "S103", "name": "Anita",  "age": 19, "math": 95, "science": 89, "english": 92},
        {"id": "S104", "name": "Kiran",  "age": 22, "math": 55, "science": 61, "english": 58},
        {"id": "S105", "name": "Sneha",  "age": 20, "math": 63, "science": 70, "english": 66},
    ]

if "enrollments" not in st.session_state:
    st.session_state.enrollments = {}   # {name: [(course, credits)]}

if "fee_records" not in st.session_state:
    st.session_state.fee_records = []

if "file_records" not in st.session_state:
    st.session_state.file_records = []

# ── Helper ─────────────────────────────────────────────────────────────
def get_grade(score):
    if score >= 90:   return "A", "Excellent"
    elif score >= 75: return "B", "Very Good"
    elif score >= 60: return "C", "Good"
    elif score >= 40: return "D", "Average"
    else:             return "F", "Needs Improvement"

# Subjects helper
def get_subjects():
    # derive subject columns from student dict keys (exclude id, name, age)
    students = st.session_state.get("students", [])
    if not students:
        return []
    keys = set()
    for s in students:
        keys.update(s.keys())
    subjects = [k for k in keys if k not in ("id", "name", "age")]
    # keep consistent ordering if possible: use existing order from first student
    first = list(students[0].keys()) if students else []
    ordered = [k for k in first if k in subjects] + sorted([k for k in subjects if k not in first])
    return ordered

def avg_score(s):
    subjects = get_subjects()
    if not subjects:
        return 0
    vals = [float(s.get(sub, 0) or 0) for sub in subjects]
    return sum(vals) / len(vals)

# ── Sidebar navigation ─────────────────────────────────────────────────
lab = st.sidebar.radio("Select Module", [
    "🏠 Home",
    "Lab 1 – Registration",
    "Lab 2 – Enrollment",
    "Lab 3 – Records",
    "Lab 4 – Search & Sort",
    "Lab 5 – Fee Calculator",
    "Lab 6 – File Handling",
    "Lab 7 – Dir Scanner",
    "Lab 8 – Analytics",
])

st.sidebar.markdown("---")
st.sidebar.caption("Python Programming Lab · All 8 modules")

# ══════════════════════════════════════════════════════════════════════
# HOME
# ══════════════════════════════════════════════════════════════════════
if lab == "🏠 Home":
    st.subheader("Dashboard Overview")
    students = st.session_state.students
    subjects = get_subjects()
    scores = [avg_score(s) for s in students]
    top = students[scores.index(max(scores))] if scores else None

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Students", len(students))
    c2.metric("Labs Covered", "8")
    c3.metric("Avg Score", f"{(sum(scores)/len(scores)) if scores else 0:.1f}")
    c4.metric("Top Student", top["name"] if top else "-")

    st.markdown("---")
    st.subheader("All Students")
    rows = []
    for s in students:
        avg = round(avg_score(s), 1)
        g, r = get_grade(avg)
        row = {"ID": s.get("id", ""), "Name": s.get("name", ""), "Age": s.get("age", "")}
        for sub in subjects:
            row[sub.title()] = s.get(sub, "")
        row.update({"Avg": avg, "Grade": g, "Remark": r})
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════
# LAB 1 – REGISTRATION
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 1 – Registration":
    st.subheader("Lab 1 – Student Registration & Grade Evaluation")
    st.info("Enter student details to register and evaluate grade using dynamic subjects.")

    subjects = get_subjects()
    with st.form("reg_form"):
        name  = st.text_input("Student Name")
        age   = st.number_input("Age", min_value=15, max_value=40, value=18)
        if subjects:
            st.write("Enter scores for existing subjects:")
            scores = {}
            for sub in subjects:
                scores[sub] = st.number_input(f"{sub.title()} Score", min_value=0.0, max_value=100.0, step=0.5, value=0.0, key=f"score_{sub}")
        else:
            scores = {}
        new_subject = st.text_input("New subject name (optional)")
        new_subject_score = st.number_input("New subject score", min_value=0.0, max_value=100.0, step=0.5, value=0.0)
        submitted = st.form_submit_button("Register Student")

    if submitted:
        if not name.strip():
            st.error("Name cannot be empty.")
        else:
            grade = 0
            remark = ""
            sid = f"S{100 + len(st.session_state.students) + 1}"
            new_student = {"id": sid, "name": name.strip(), "age": age}
            for sub, score_val in scores.items():
                new_student[sub] = score_val
            if new_subject.strip():
                new_subject_key = new_subject.strip().lower().replace(" ", "_")
                new_student[new_subject_key] = new_subject_score
                scores[new_subject_key] = new_subject_score
            if not any(k not in {"id", "name", "age"} for k in new_student):
                new_student["subject1"] = new_subject_score
                scores["subject1"] = new_subject_score
            avg = round(sum(scores.values()) / len(scores) if scores else 0, 1)
            grade, remark = get_grade(avg)
            st.session_state.students.append(new_student)
            save_data()
            st.success(f"✅ Registered **{name}** with ID **{sid}**")
            col1, col2, col3 = st.columns(3)
            col1.metric("Avg Score", avg)
            col2.metric("Grade", grade)
            col3.metric("Remark", remark)

    st.markdown("---")
    st.markdown("**Grade Scale**")
    scale = pd.DataFrame({
        "Score Range": ["90–100", "75–89", "60–74", "40–59", "Below 40"],
        "Grade": ["A", "B", "C", "D", "F"],
        "Remark": ["Excellent", "Very Good", "Good", "Average", "Needs Improvement"]
    })
    st.table(scale)

# ══════════════════════════════════════════════════════════════════════
# LAB 2 – ENROLLMENT
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 2 – Enrollment":
    st.subheader("Lab 2 – Course Enrollment Management")
    st.info("Add courses for a student. Max 5 courses. Invalid credits are skipped.")

    names = [s["name"] for s in st.session_state.students]
    selected = st.selectbox("Select Student", names)

    with st.form("enroll_form"):
        course  = st.text_input("Course Name")
        credits = st.text_input("Credits (positive integer)")
        add     = st.form_submit_button("Add Course")

    enrolled = st.session_state.enrollments.get(selected, [])

    if add:
        if not course.strip():
            st.error("Course name cannot be empty. Skipping... (continue)")
        elif not credits.isdigit():
            st.error("Invalid credit value! Skipping entry... (continue)")
        elif int(credits) <= 0:
            st.error("Credits must be positive! Skipping entry... (continue)")
        elif len(enrolled) >= 5:
            st.warning("Maximum course limit (5) reached! (break)")
        elif any(c[0].lower() == course.strip().lower() for c in enrolled):
            st.warning("Course already enrolled.")
        else:
            enrolled.append((course.strip(), int(credits)))
            st.session_state.enrollments[selected] = enrolled
            # persist
            save_data()
            st.success(f"✅ Added **{course}** ({credits} credits)")

    st.markdown("---")
    st.subheader(f"Enrollment Report – {selected}")
    if enrolled:
        df = pd.DataFrame(enrolled, columns=["Course", "Credits"])
        st.dataframe(df, use_container_width=True)
        st.metric("Total Credits", sum(c[1] for c in enrolled))
        st.metric("Courses Enrolled", f"{len(enrolled)} / 5")
    else:
        st.write("No courses enrolled yet.")

# ══════════════════════════════════════════════════════════════════════
# LAB 3 – RECORDS
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 3 – Records":
    st.subheader("Lab 3 – Student Record Management using Data Structures")
    st.info("Student records stored in a list of dictionaries. Sets used for event analysis.")

    # Student records
    st.markdown("**Student Records (List of Dictionaries)**")
    subjects = get_subjects()
    rows = [{"Name": s.get("name"), "Age": s.get("age"),
             "Grades": [s.get(sub) for sub in subjects],
             "Avg": round(avg_score(s), 1)}
            for s in st.session_state.students]
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    st.markdown("---")
    st.markdown("**Event Participation Analysis (Sets)**")

    event_A = {"Priya", "Rahul", "Anita", "Kiran"}
    event_B = {"Rahul", "Anita", "Sneha"}

    col1, col2 = st.columns(2)
    col1.write("**Event A participants:**")
    col1.write(", ".join(sorted(event_A)))
    col2.write("**Event B participants:**")
    col2.write(", ".join(sorted(event_B)))

    c1, c2, c3 = st.columns(3)
    c1.success("**Common (A ∩ B):**\n\n" + ", ".join(sorted(event_A & event_B)))
    c2.info("**All (A ∪ B):**\n\n" + ", ".join(sorted(event_A | event_B)))
    c3.warning("**Only in A (A − B):**\n\n" + ", ".join(sorted(event_A - event_B)))

# ══════════════════════════════════════════════════════════════════════
# LAB 4 – SEARCH & SORT
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 4 – Search & Sort":
    st.subheader("Lab 4 – Sorting and Searching Student IDs")
    st.info("Sort student IDs using Bubble Sort / Selection Sort, then search using Linear / Binary Search.")

    ids = [int(s["id"][1:]) for s in st.session_state.students]
    st.write("**Original IDs:**", ids)

    # Bubble Sort
    bubble = ids[:]
    n = len(bubble)
    for i in range(n):
        for j in range(n - i - 1):
            if bubble[j] > bubble[j + 1]:
                bubble[j], bubble[j + 1] = bubble[j + 1], bubble[j]

    # Selection Sort
    selection = ids[:]
    n = len(selection)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if selection[j] < selection[min_idx]:
                min_idx = j
        selection[i], selection[min_idx] = selection[min_idx], selection[i]

    col1, col2 = st.columns(2)
    col1.success(f"**Bubble Sort:** {bubble}")
    col2.success(f"**Selection Sort:** {selection}")

    st.markdown("---")
    st.markdown("**Search**")

    col1, col2 = st.columns(2)
    target = col1.number_input("Enter Target ID number", min_value=100, max_value=999, value=103)
    algo   = col2.selectbox("Algorithm", ["Linear Search", "Binary Search"])

    if st.button("Search"):
        sorted_ids = bubble  # already sorted

        if algo == "Linear Search":
            found = -1
            steps = []
            for i, v in enumerate(sorted_ids):
                steps.append(f"Step {i+1}: checking {v}")
                if v == target:
                    found = i
                    break
            if found != -1:
                name = next((s["name"] for s in st.session_state.students if s["id"]==f"S{sorted_ids[found]}"), "")
                st.success(f"✅ Linear Search: ID S{target} found at index {found} — {name}")
            else:
                st.error(f"❌ ID S{target} not found.")
            with st.expander("Search Steps"):
                for step in steps:
                    st.write(step)

        else:  # Binary Search
            lo, hi = 0, len(sorted_ids) - 1
            found = -1
            steps = []
            while lo <= hi:
                mid = (lo + hi) // 2
                steps.append(f"lo={lo}, mid={mid}, hi={hi} → checking {sorted_ids[mid]}")
                if sorted_ids[mid] == target:
                    found = mid; break
                elif sorted_ids[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid - 1
            if found != -1:
                name = next((s["name"] for s in st.session_state.students if s["id"]==f"S{sorted_ids[found]}"), "")
                st.success(f"✅ Binary Search: ID S{target} found at index {found} — {name}")
            else:
                st.error(f"❌ ID S{target} not found.")
            with st.expander("Search Steps"):
                for step in steps:
                    st.write(step)

# ══════════════════════════════════════════════════════════════════════
# LAB 5 – FEE CALCULATOR
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 5 – Fee Calculator":
    st.subheader("Lab 5 – Student Fee Calculation using Functions")
    st.info("Uses a Python function with default parameters to calculate total fee.")

    # The function
    def calculate_fee(tuition_fee, hostel_fee=0, transportation_fee=0):
        return tuition_fee + hostel_fee + transportation_fee

    with st.form("fee_form"):
        name      = st.text_input("Student Name")
        tuition   = st.number_input("Tuition Fee (₹)", min_value=0, value=50000, step=1000)
        hostel    = st.number_input("Hostel Fee (₹) — optional", min_value=0, value=0, step=1000)
        transport = st.number_input("Transport Fee (₹) — optional", min_value=0, value=0, step=500)
        calc      = st.form_submit_button("Calculate Fee")

    if calc:
        total = calculate_fee(tuition, hostel_fee=hostel, transportation_fee=transport)
        st.success(f"**Total Fee for {name or 'Student'}: ₹ {total:,}**")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Tuition", f"₹{tuition:,}")
        col2.metric("Hostel", f"₹{hostel:,}")
        col3.metric("Transport", f"₹{transport:,}")
        col4.metric("Total", f"₹{total:,}")
        st.session_state.fee_records.append(
            {"Name": name or "Student", "Tuition": tuition,
             "Hostel": hostel, "Transport": transport, "Total": total}
        )
        # persist
        save_data()

    if st.session_state.fee_records:
        st.markdown("---")
        st.subheader("Fee Records")
        st.dataframe(pd.DataFrame(st.session_state.fee_records), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════
# LAB 6 – FILE HANDLING 
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 6 – File Handling":
    st.subheader("Lab 6 – File Handling for Academic Records")
    st.info("Write student records to a file, then read them back and generate a report.")

    col1, col2 = st.columns(2)

    if col1.button("📝 Write Records to File"):
        records = []
        records.append("ID,Name,Marks")
        for s in st.session_state.students:
            subjects = get_subjects()
            avg = round(avg_score(s), 1)
            records.append(f"{s['id']},{s['name']},{avg}")
        st.session_state.file_records = records
        # write a physical file and persist session
        try:
            with open(RECORDS_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(records))
            st.success("✅ Records written to student_records.txt successfully.")
        except Exception as e:
            st.warning(f"Saved in session but failed to write {RECORDS_FILE}: {e}")

        save_data()

    if col2.button("📖 Read & Generate Report"):
        if not st.session_state.file_records:
            st.warning("No records found. Click 'Write Records' first.")
        else:
            st.markdown("**File Contents (student_records.txt):**")
            st.code("\n".join(st.session_state.file_records), language="text")

            data = []
            for line in st.session_state.file_records[1:]:
                parts = line.split(",")
                data.append({"ID": parts[0], "Name": parts[1], "Marks": float(parts[2])})

            df = pd.DataFrame(data)
            total = len(df)
            average = round(df["Marks"].mean(), 1)
            top_row = df.loc[df["Marks"].idxmax()]

            st.markdown("---")
            st.markdown("**Generated Report:**")
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Students", total)
            c2.metric("Average Marks", average)
            c3.metric("Top Student", f"{top_row['Name']} ({top_row['Marks']})")

# ══════════════════════════════════════════════════════════════════════
# LAB 7 – DIRECTORY SCANNER
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 7 – Dir Scanner":
    st.subheader("Lab 7 – Directory Scanner with Exception Handling")
    st.info("Enter a real folder path on your machine to scan it. Uses os.walk and try-except.")

    # User-defined exception
    class MissingFileOrFolderError(Exception):
        pass

    path = st.text_input("Enter Directory Path", placeholder="e.g. C:/Users/YourName/Documents")

    if st.button("Scan Directory"):
        if not path.strip():
            st.error("Please enter a directory path.")
        else:
            try:
                if not os.path.exists(path):
                    raise FileNotFoundError(f"Invalid directory path: {path}")

                st.success(f"Scanning: {path}")
                tree_lines = []

                for root, dirs, files in os.walk(path):
                    level = root.replace(path, "").count(os.sep)
                    indent = "    " * level
                    folder_name = os.path.basename(root)
                    tree_lines.append(f"{indent}📁 {folder_name}/")

                    sub_indent = "    " * (level + 1)
                    for f in files:
                        tree_lines.append(f"{sub_indent}📄 {f}")

                    if not files and not dirs:
                        raise MissingFileOrFolderError(f"Empty folder: {root}")

                st.code("\n".join(tree_lines), language="text")

            except FileNotFoundError as e:
                st.error(f"Error: {e}")
            except MissingFileOrFolderError as e:
                st.warning(f"Custom Error: {e}")
                if tree_lines:
                    st.code("\n".join(tree_lines), language="text")
            except Exception as e:
                st.error(f"Unexpected Error: {e}")

# ══════════════════════════════════════════════════════════════════════
# LAB 8 – ANALYTICS
# ══════════════════════════════════════════════════════════════════════
elif lab == "Lab 8 – Analytics":
    st.subheader("Lab 8 – Student Performance Analytics")
    st.info("Uses NumPy for statistics and Matplotlib for charts.")

    students = st.session_state.students
    subjects = get_subjects()
    names = [s.get("name", "") for s in students]

    # build score arrays per subject
    scores = {sub: [float(s.get(sub, 0) or 0) for s in students] for sub in subjects}
    scores_np = np.array([scores[sub] for sub in subjects]) if subjects else np.array([])

    st.markdown("**NumPy Statistical Summary**")
    stats_data = {
        "Subject": [sub.title() for sub in subjects],
        "Mean":   [round(float(np.mean(scores_np[i])) if subjects else 0, 1) for i in range(len(subjects))],
        "Median": [round(float(np.median(scores_np[i])) if subjects else 0, 1) for i in range(len(subjects))],
        "Std Dev":[round(float(np.std(scores_np[i])) if subjects else 0, 1) for i in range(len(subjects))],
        "Max":    [round(float(np.max(scores_np[i])) if subjects else 0, 1) for i in range(len(subjects))],
        "Min":    [round(float(np.min(scores_np[i])) if subjects else 0, 1) for i in range(len(subjects))],
    }
    st.dataframe(pd.DataFrame(stats_data), use_container_width=True)

    # Top performers
    st.markdown("**Top Performers**")
    if subjects:
        for sub in subjects:
            vals = scores[sub]
            if vals:
                idx = int(np.argmax(vals))
                st.write(f"**{sub.title()}:** {names[idx]} ({vals[idx]})")
    else:
        st.write("No subject data available.")

    st.markdown("---")

    # Chart 1 – Average per subject
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Average Scores per Subject**")
        fig1, ax1 = plt.subplots(figsize=(4, 3))
        means = [np.mean(scores[sub]) if subjects else 0 for sub in subjects]
        ax1.bar([sub.title() for sub in subjects], means, color=["#1f77b4"] * len(subjects))
        ax1.set_ylim(0, 100)
        ax1.set_ylabel("Average Score")
        ax1.set_title("Average per Subject")
        for i, v in enumerate(means):
            ax1.text(i, v + 1, f"{v:.1f}", ha="center", fontsize=9)
        st.pyplot(fig1)
        plt.close(fig1)

    # Chart 2 – Student comparison
    with col2:
        st.markdown("**Student Performance Comparison**")
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        x = np.arange(len(names))
        if subjects:
            w = 0.8 / max(1, len(subjects))
            for i, sub in enumerate(subjects):
                offsets = x - 0.4 + i * w + w/2
                ax2.bar(offsets, scores[sub], w, label=sub.title())
        ax2.set_xticks(x)
        ax2.set_xticklabels(names, fontsize=7)
        ax2.set_ylim(0, 100)
        ax2.set_ylabel("Score")
        ax2.set_title("Student Comparison")
        ax2.legend(fontsize=7)
        st.pyplot(fig2)
        plt.close(fig2)

    # Pandas describe
    st.markdown("---")
    st.markdown("**Pandas describe() Output**")
    perf = {"Name": names}
    for sub in subjects:
        perf[sub.title()] = scores[sub]
    df_perf = pd.DataFrame(perf)
    st.dataframe(df_perf.describe().round(2), use_container_width=True)