
import streamlit as st
import pandas as pd
import subprocess
import tempfile
from datetime import datetime

TEMPLATE_PATH = "winner_template_full_with_scope.tex"

# 21 defined scope items to track checkbox status
SCOPE_ITEMS = [
    "Demo", "Reno", "Civil Engineering & Utilities", "Parking & Transit", "Landscape",
    "Structural", "Mechanical", "Electrical", "Plumbing", "Fire Protection", "HazMat",
    "FFE/Appliance", "Acoustics", "Signage", "Information Technology (ET)", "Audio Visual",
    "Security/ISSAC", "ADA", "Code Review", "Food Services", "Sustainability"
]

def scope_block(row):
    scope = "\n\\begin{itemize}[leftmargin=1.5em]\n"
    for item in SCOPE_ITEMS:
        match_col = [c for c in row.index if item.lower() in c.lower()]
        val = row[match_col[0]] if match_col else ""
        checked = str(val).strip().lower() in ("true", "yes", "✔", "☑", "checked", "1")
        box = "☑" if checked else "☐"
        scope += f"  \\item {box} {item}\n"
    scope += "\\end{itemize}\n"
    return scope

def fill_template(row, tex_template):
    replacements = {
        "{{PROJECT_NAME}}": row["Project Title"],
        "{{WEBTMA_REQUEST}}": str(int(row["WebTMA Request #"])),
        "{{WEBTMA_ESTIMATE}}": str(int(row["WebTMA Estimate #"])),
        "{{PROJECT_SPONSOR}}": row["Project Sponsor:"],
        "{{USER_GROUP}}": row["User Group/School/College: "],
        "{{ESTIMATOR}}": row["Launch Estimator/PM:"],
        "{{DESIGN_MANAGER}}": row["Launch Design Manager:"],
        "{{TODAYS_DATE}}": row["Date"].strftime("%Y-%m-%d") if not pd.isna(row["Date"]) else "",
        "{{PROJECT_LOCATION}}": row["Project Location: "],
        "{{PURPOSE}}": row["Purpose/Background/Need for project: "],
        "{{OUT_OF_SCOPE}}": row["Out of scope: "],
        "{{DRR}}": str(row["DRR"]),
        "{{FUNDING_REQUEST}}": str(row["Current Funding Request"]),
        "{{BUDGET_ESTIMATE}}": str(row["Total Project Budget (Estimate)"]),
        "{{MILESTONES}}": row["Project Milestones"],
        "{{GOALS}}": row["Goals and objectives"],
        "{{RISKS}}": row["Known Risks or Assumptions"],
        "{{STAKEHOLDERS}}": row["Key Stakeholders"],
        "{{PROGRAMMING_DATE}}": pd.to_datetime(row["Programming Start Date"]).strftime("%Y-%m-%d"),
        "{{PROCUREMENT_DATE}}": pd.to_datetime(row["Procurement Start Date"]).strftime("%Y-%m-%d"),
        "{{DESIGN_DATE}}": pd.to_datetime(row["Design Start Date"]).strftime("%Y-%m-%d"),
        "{{CONSTRUCTION_DATE}}": pd.to_datetime(row["Construction Start Date"]).strftime("%Y-%m-%d"),
        "{{CLOSEOUT_START}}": pd.to_datetime(row["Closeout Start Date"]).strftime("%Y-%m-%d"),
        "{{CLOSEOUT_END}}": pd.to_datetime(row["Closeout End Date"]).strftime("%Y-%m-%d"),
        "{{SCOPE_ITEMS}}": scope_block(row)
    }

    for key, val in replacements.items():
        tex_template = tex_template.replace(key, str(val))

    return tex_template

def compile_latex(tex_code):
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_path = f"{tmpdir}/output.tex"
        with open(tex_path, "w") as f:
            f.write(tex_code)

        subprocess.run(["pdflatex", "output.tex"], cwd=tmpdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        with open(f"{tmpdir}/output.pdf", "rb") as f:
            return f.read()

# Streamlit UI
st.title("OPR PDF Generator")

uploaded = st.file_uploader("Upload OPR Smartsheet Export (.xlsx)", type="xlsx")
if uploaded:
    df = pd.read_excel(uploaded)
    df = df.dropna(subset=["Project Title"])

    st.write("Select a Project to Generate:")
    selection = st.selectbox("Project Title", df["Project Title"].dropna().unique())

    row = df[df["Project Title"] == selection].iloc[0]
    with open(TEMPLATE_PATH, "r") as f:
        tex_template = f.read()

    filled_tex = fill_template(row, tex_template)
    pdf_bytes = compile_latex(filled_tex)

    st.download_button("Download PDF", pdf_bytes, file_name=f"{selection}_OPR.pdf", mime="application/pdf")
