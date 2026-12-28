import io
import pandas as pd
import streamlit as st
from core.bearing_capacity import calculate_bearing_capacity
from core.settlement import immediate_elastic_settlement, consolidation_settlement, layered_elastic_settlement
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="SFDBC | Shallow Foundation Design", page_icon="🏗️", layout="wide")
st.title("SFDBC")
st.caption("Shallow Foundation Design & Bearing Capacity Software | Engineering prototype v0.1")

with st.sidebar:
    st.header("Project information")
    project = st.text_input("Project name", "Sample Shallow Foundation")
    client = st.text_input("Client / Organization", "")
    location = st.text_input("Location", "")
    engineer = st.text_input("Prepared by", "")
    st.divider()
    st.warning("Prototype only. Verify all equations and factors against the adopted licensed standards before design use.")

tabs = st.tabs(["Foundation & loading", "Soil profile", "Bearing capacity", "Settlement", "Advanced analysis", "Reports & notes"])

with tabs[0]:
    st.subheader("Foundation geometry")
    c1, c2, c3 = st.columns(3)
    with c1:
        shape = st.selectbox("Foundation shape", ["Rectangular", "Square", "Strip", "Circular"])
        B = st.number_input("Width / diameter B (m)", min_value=0.1, value=2.0, step=0.1)
    with c2:
        L = st.number_input("Length L (m)", min_value=0.1, value=2.0, step=0.1, disabled=(shape in ["Square","Circular","Strip"]))
        if shape == "Square": L = B
        if shape == "Circular": L = B
        if shape == "Strip": L = max(L, 10.0)
        Df = st.number_input("Foundation depth Df (m)", min_value=0.0, value=1.5, step=0.1)
    with c3:
        fos = st.number_input("Factor of safety", min_value=1.0, value=3.0, step=0.1)
        load_angle = st.number_input("Load inclination from vertical (degrees)", min_value=0.0, max_value=89.0, value=0.0)
    st.subheader("Foundation loading")
    a,b,c,d = st.columns(4)
    with a: V = st.number_input("Vertical load V (kN)", min_value=0.0, value=500.0, step=10.0)
    with b: H = st.number_input("Horizontal load H (kN)", min_value=0.0, value=0.0, step=10.0)
    with c: Mx = st.number_input("Moment Mx (kN·m)", value=0.0, step=5.0)
    with d: My = st.number_input("Moment My (kN·m)", value=0.0, step=5.0)
    eB = (abs(Mx/V) if V > 0 else 0.0)
    eL = (abs(My/V) if V > 0 else 0.0)
    st.info(f"Calculated eccentricities: eB = {eB:.3f} m; eL = {eL:.3f} m. Effective dimensions will be B' = B − 2eB and L' = L − 2eL.")

with tabs[1]:
    st.subheader("Representative soil parameters at foundation level")
    s1,s2,s3 = st.columns(3)
    with s1:
        soil_type = st.selectbox("Soil model", ["c-phi soil", "Cohesionless soil (c = 0)", "Cohesive soil (phi = 0)"])
        cohesion = st.number_input("Effective cohesion c' (kPa)", min_value=0.0, value=10.0)
        phi = st.number_input("Effective friction angle φ' (degrees)", min_value=0.0, max_value=45.0, value=30.0)
    with s2:
        gamma = st.number_input("Bulk / moist unit weight γ (kN/m³)", min_value=1.0, value=18.0)
        gamma_sat = st.number_input("Saturated unit weight γsat (kN/m³)", min_value=1.0, value=20.0)
        wt_depth = st.number_input("Water table depth below ground (m)", min_value=0.0, value=10.0)
    with s3:
        E = st.number_input("Young's modulus E (kPa)", min_value=100.0, value=20000.0, step=1000.0)
        nu = st.number_input("Poisson's ratio ν", min_value=0.0, max_value=0.49, value=0.30, step=0.01)
        st.caption("Use interpreted characteristic/design values supported by the geotechnical investigation.")
    if soil_type == "Cohesionless soil (c = 0)": cohesion = 0.0
    if soil_type == "Cohesive soil (phi = 0)": phi = 0.0

with tabs[2]:
    st.subheader("Bearing capacity calculation")
    st.markdown("The engine uses a transparent preliminary IS 6403-style bearing-capacity framework. Its factor formulations require verification against the project-adopted edition of IS 6403.")
    run = st.button("Calculate bearing capacity", type="primary", key="run_bearing")
    if run:
        try:
            result = calculate_bearing_capacity(
                B=B, L=L, Df=Df, c=cohesion, phi=phi, gamma=gamma,
                gamma_sat=gamma_sat, water_table_depth=wt_depth, q_applied=V,
                fos=fos, load_angle_deg=load_angle, eB=eB, eL=eL, shape=shape
            )
            st.session_state["bearing_result"] = result
            st.session_state["bearing_inputs"] = {"B":B,"L":L,"Df":Df,"c":cohesion,"phi":phi,"gamma":gamma,"gamma_sat":gamma_sat,"wt_depth":wt_depth,"V":V,"fos":fos,"shape":shape}
        except Exception as ex:
            st.error(str(ex))
    result = st.session_state.get("bearing_result")
    if result:
        k1,k2,k3,k4 = st.columns(4)
        k1.metric("Net safe bearing pressure", f'{result["net_safe"]:.1f} kPa')
        k2.metric("Gross safe bearing pressure", f'{result["gross_safe"]:.1f} kPa')
        k3.metric("Net ultimate pressure", f'{result["net_ultimate"]:.1f} kPa')
        k4.metric("Applied pressure", f'{result["applied_pressure"]:.1f} kPa')
        st.subheader("Calculation breakdown")
        rows = [
            ("Bearing factor Nc", result["Nc"]), ("Bearing factor Nq", result["Nq"]), ("Bearing factor Nγ", result["Ngamma"]),
            ("Shape factors sc / sq / sγ", f'{result["sc"]:.3f} / {result["sq"]:.3f} / {result["sgamma"]:.3f}'),
            ("Depth factors dc / dq / dγ", f'{result["dc"]:.3f} / {result["dq"]:.3f} / {result["dgamma"]:.3f}'),
            ("Inclination factor", result["inclination_factor"]), ("Groundwater factor", result["water_table_factor"]),
            ("Cohesion contribution", result["cohesion_term"]), ("Surcharge contribution", result["surcharge_term"]),
            ("Unit-weight contribution", result["unit_weight_term"]), ("Effective footing area", result["effective_area"]),
        ]
        st.dataframe(pd.DataFrame(rows, columns=["Parameter","Value"]), use_container_width=True, hide_index=True)
        if result["applied_pressure"] <= result["gross_safe"]:
            st.success("Applied average pressure is not greater than the calculated gross safe pressure (preliminary check only).")
        else:
            st.error("Applied average pressure exceeds the calculated gross safe pressure.")
        st.caption("Confirm whether the applied load includes footing self-weight, backfill and other relevant actions. The current applied pressure is V / effective area.")
    else:
        st.info("Enter project inputs and select Calculate bearing capacity.")

with tabs[3]:
    st.subheader("Settlement analysis")
    q_set = st.number_input("Net foundation pressure for settlement (kPa)", min_value=0.0, value=100.0)
    st.markdown("**Immediate settlement — simplified elastic estimate**")
    influence = st.number_input("Elastic influence factor (user-selected)", min_value=0.01, value=1.0, step=0.1)
    if st.button("Calculate immediate settlement"):
        try:
            sr = immediate_elastic_settlement(q_set, B, E, nu, influence)
            st.metric("Immediate settlement", f'{sr["settlement_mm"]:.2f} mm')
            st.session_state["immediate_result"] = sr
        except Exception as ex: st.error(str(ex))
    st.divider()
    st.markdown("**One-dimensional consolidation settlement**")
    x1,x2,x3 = st.columns(3)
    with x1: Hc = st.number_input("Compressible layer thickness H (m)", min_value=0.1, value=5.0)
    with x2: Cc = st.number_input("Compression index Cc", min_value=0.0, value=0.30)
    with x3: e0 = st.number_input("Initial void ratio e0", min_value=0.0, value=0.80)
    y1,y2 = st.columns(2)
    with y1: sig0 = st.number_input("Initial effective stress σ'0 (kPa)", min_value=0.1, value=100.0)
    with y2: dsig = st.number_input("Stress increase Δσ' (kPa)", min_value=0.0, value=50.0)
    if st.button("Calculate consolidation settlement"):
        try:
            cr = consolidation_settlement(Hc, Cc, e0, sig0, dsig)
            st.metric("Consolidation settlement", f'{cr["settlement_mm"]:.2f} mm')
            st.session_state["consolidation_result"] = cr
        except Exception as ex: st.error(str(ex))
    st.warning("For overconsolidated soils, use appropriate recompression/virgin compression segments and preconsolidation stress. Stress increase must be calculated at representative layer depths.")

with tabs[4]:
    st.subheader("Advanced analysis — layered soil settlement")
    st.caption("Enter a simplified equivalent stress influence factor for each compressible sublayer. This is not a rigorous layered elastic solution.")
    n_layers = st.number_input("Number of sublayers", min_value=1, max_value=10, value=3, step=1)
    layer_rows = []
    cols = st.columns(3)
    for i in range(int(n_layers)):
        with cols[i % 3]:
            st.markdown(f"**Layer {i+1}**")
            th = st.number_input(f"Thickness (m) — layer {i+1}", min_value=0.1, value=2.0, key=f"th_{i}")
            em = st.number_input(f"Modulus (kPa) — layer {i+1}", min_value=100.0, value=20000.0, key=f"em_{i}")
            inf = st.number_input(f"Stress influence — layer {i+1}", min_value=0.0, max_value=1.0, value=max(0.2, 1.0-0.2*i), key=f"inf_{i}")
            layer_rows.append({"thickness_m":th,"modulus_kpa":em,"stress_influence":inf})
    if st.button("Calculate layered settlement"):
        try:
            lr = layered_elastic_settlement(q_set, layer_rows)
            st.metric("Summed layered settlement", f'{lr["settlement_mm"]:.2f} mm')
            st.dataframe(pd.DataFrame(lr["layers"]), use_container_width=True, hide_index=True)
            st.session_state["layered_result"] = lr
        except Exception as ex: st.error(str(ex))
    st.divider()
    st.subheader("Design criteria")
    allow_set = st.number_input("Permissible total settlement (mm)", min_value=1.0, value=25.0)
    if "immediate_result" in st.session_state:
        st.write(f'Immediate settlement check: {st.session_state["immediate_result"]["settlement_mm"]:.2f} / {allow_set:.1f} mm')
    if "consolidation_result" in st.session_state:
        st.write(f'Consolidation settlement check: {st.session_state["consolidation_result"]["settlement_mm"]:.2f} / {allow_set:.1f} mm')
    st.caption("The software does not yet calculate differential settlement or time-rate consolidation.")

with tabs[5]:
    st.subheader("Calculation report")
    st.write("Generate a project summary from the latest bearing-capacity calculation.")
    if st.button("Generate PDF report"):
        if "bearing_result" not in st.session_state:
            st.error("Calculate bearing capacity first.")
        else:
            br = st.session_state["bearing_result"]
            bi = st.session_state["bearing_inputs"]
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
            styles = getSampleStyleSheet()
            story = [Paragraph("SFDBC — Shallow Foundation Calculation Summary", styles["Title"]), Spacer(1,10)]
            for line in [f"Project: {project}", f"Client: {client}", f"Location: {location}", f"Prepared by: {engineer}", f"Foundation: {bi['shape']}", f"Dimensions: B = {bi['B']:.3f} m, L = {bi['L']:.3f} m, Df = {bi['Df']:.3f} m", f"Soil: c = {bi['c']:.2f} kPa, phi = {bi['phi']:.2f}°, gamma = {bi['gamma']:.2f} kN/m³", f"Factor of safety: {bi['fos']:.2f}"]:
                story.append(Paragraph(line, styles["BodyText"]))
            story.append(Spacer(1,12))
            data = [["Output","Value"],["Net ultimate bearing pressure",f"{br['net_ultimate']:.2f} kPa"],["Net safe bearing pressure",f"{br['net_safe']:.2f} kPa"],["Gross safe bearing pressure",f"{br['gross_safe']:.2f} kPa"],["Applied average pressure",f"{br['applied_pressure']:.2f} kPa"],["Effective area",f"{br['effective_area']:.3f} m²"]]
            tbl = Table(data, colWidths=[300,150])
            tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce6f1")),("GRID",(0,0),(-1,-1),0.5,colors.grey),("PADDING",(0,0),(-1,-1),6)]))
            story.append(tbl)
            story.append(Spacer(1,12))
            story.append(Paragraph("<b>Engineering limitation:</b> Preliminary calculation framework only. Verify equations, correction factors, groundwater treatment, load combinations and code clauses against the adopted licensed standards. Independent checking is mandatory before design use.", styles["BodyText"]))
            doc.build(story)
            st.download_button("Download PDF report", data=buffer.getvalue(), file_name="SFDBC_calculation_report.pdf", mime="application/pdf")
    if st.button("Prepare Excel calculation data"):
        if "bearing_result" not in st.session_state:
            st.error("Calculate bearing capacity first.")
        else:
            out = io.BytesIO()
            with pd.ExcelWriter(out, engine="openpyxl") as writer:
                pd.DataFrame([st.session_state["bearing_inputs"]]).to_excel(writer, index=False, sheet_name="Inputs")
                pd.DataFrame([st.session_state["bearing_result"]]).to_excel(writer, index=False, sheet_name="Bearing Results")
                pd.DataFrame([st.session_state.get("immediate_result", {})]).to_excel(writer, index=False, sheet_name="Immediate Settlement")
                pd.DataFrame([st.session_state.get("consolidation_result", {})]).to_excel(writer, index=False, sheet_name="Consolidation")
            st.download_button("Download Excel workbook", data=out.getvalue(), file_name="SFDBC_calculations.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.divider()
    st.markdown("### Applicable standards to verify")
    st.markdown("""
    - IS 6403 — Determination of bearing capacity of shallow foundations.
    - IS 8009 (Part 1) — Calculation of settlement of shallow foundations.
    - IS 1904 — General requirements for design and construction of foundations.
    - Relevant project specifications, amendments and other applicable Indian Standards.
    """)
    st.error("Do not issue this prototype's outputs as final design values without code-clause verification, benchmark testing and independent geotechnical review.")
