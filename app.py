"""Streamlit interface for live scans, prompt review and evidence exploration."""
from __future__ import annotations
import uuid
from pathlib import Path
import pandas as pd
import streamlit as st
from analyzer import metrics
from config import ROOT, load_config
from opportunity_engine import generate_opportunities
from report_generator import export_csv, export_html
from scanner import load_results, run_scan
from prompt_manager import validate_prompts

st.set_page_config(page_title="GEO Citation Intelligence", page_icon="◎", layout="wide")
try:
    deployed_api_key=st.secrets.get("OPENAI_API_KEY", "")
except Exception:
    # Streamlit raises when no local secrets file or hosted secrets are configured.
    deployed_api_key=""
cfg=load_config(api_key=deployed_api_key); st.title("GEO Citation Intelligence")
st.caption("AI search visibility research for Ritual · United States · Independent portfolio project")
st.info("Marketing intelligence only. Supplement claims and recommendations require human review; this is not medical advice.")
@st.cache_data
def load_prompts(): return pd.read_csv(ROOT/"prompts.csv", keep_default_na=False)
prompts_df=load_prompts(); prompt_records=prompts_df.to_dict("records")
if "results" not in st.session_state: st.session_state.results=[]
if "demo" not in st.session_state: st.session_state.demo=False
with st.sidebar:
    st.header("Research controls")
    mode=st.radio("Data source",["Demo fixture","Saved live runs","Run live scan"])
    if mode=="Demo fixture":
        st.session_state.demo=True
        st.session_state.results=pd.read_json(ROOT/"data/demo/demo_results.json").to_dict("records")
    elif mode=="Saved live runs":
        st.session_state.demo=False; st.session_state.results=load_results()
    else:
        st.session_state.demo=False
        count=st.slider("Prompts to scan",1,len(prompt_records),len(prompt_records))
        st.caption("Each selected prompt is one Responses API request. Web search and model tokens may be billed.")
        run_id=st.text_input("Run ID (reuse to resume)",value=uuid.uuid4().hex[:10],key="runid")
        prompt_errors=validate_prompts(prompts_df)
        if st.button("Start / resume scan",type="primary",disabled=bool(prompt_errors)):
            with st.spinner("Scanning prompts and saving each completed response..."):
                try: st.session_state.results=run_scan(prompt_records[:count],cfg,run_id)
                except Exception as e: st.error(str(e))
    st.divider(); st.caption(f"Target: {cfg['brand']['name']} · Competitors: {', '.join(c['name'] for c in cfg['competitors'])}")

results=st.session_state.results
if not results:
    st.warning("No results loaded. Select demo mode, load saved runs, or configure an API key to scan.")
    st.stop()
statuses=sorted({r.get("status","") for r in results})
intents=sorted({r.get("intent","") for r in results})
st.sidebar.subheader("Filters")
chosen_status=st.sidebar.multiselect("Run status",statuses,default=statuses)
chosen_intents=st.sidebar.multiselect("Prompt intent",intents,default=intents)
journeys=sorted({r.get("journey_stage","") for r in results if r.get("journey_stage")})
chosen_journeys=st.sidebar.multiselect("Buyer journey",journeys,default=journeys)
competitor_names=[c["name"] for c in cfg["competitors"]]
chosen_competitors=st.sidebar.multiselect("Competitor",competitor_names,default=competitor_names)
filtered=[r for r in results if r.get("status") in chosen_status and r.get("intent") in chosen_intents and (not r.get("journey_stage") or r.get("journey_stage") in chosen_journeys)]
if chosen_competitors != competitor_names:
    filtered=[r for r in filtered if any(n in (r.get("competitors_mentioned",[])+r.get("competitors_cited",[])+r.get("competitors_recommended",[])) for n in chosen_competitors)]
if st.session_state.demo: st.warning("DEMONSTRATION DATA — synthetic fixture; not API results and not evidence about current AI visibility.")
m=metrics(filtered,cfg["brand"],cfg["competitors"])
tabs=st.tabs(["Overview","Prompt explorer","Brand visibility","Competitors","Citation sources","Opportunity intelligence","Marketing actions","Export"])
with tabs[0]:
    st.subheader("Executive summary")
    st.write(f"{m['attempted']} attempts · {m['successful']} successful · {m['failed']} failed")
    cols=st.columns(3)
    for col,(name,key) in zip(cols,[("Mention rate","brand_mention"),("Citation rate","brand_citation"),("Recommendation rate","brand_recommendation")]):
        v=m[key]; col.metric(name,"n/a" if v['percent'] is None else f"{v['percent']}%",help=f"{v['count']} / {v['denominator']} successful responses")
    st.caption("Mention, recommendation, and citation are measured separately. Each prompt response counts once.")
    st.bar_chart(pd.DataFrame({"Responses":[m['brand_mention']['count'],m['brand_citation']['count'],m['brand_recommendation']['count']]},index=["Mention","Citation","Recommendation"]))
with tabs[1]:
    st.subheader("Prompt explorer")
    errors=validate_prompts(prompts_df)
    if errors: st.error(" · ".join(errors))
    with st.expander("Manage prompts (edit, add, remove, validate)"):
        edited=st.data_editor(prompts_df,num_rows="dynamic",width="stretch",key="prompt_editor")
        st.caption("Edits are saved to prompts.csv only when you click Save prompts.")
        if st.button("Save prompts"):
            validation=validate_prompts(edited)
            if validation: st.error(" · ".join(validation))
            else:
                edited.to_csv(ROOT/"prompts.csv",index=False)
                st.cache_data.clear(); st.success("Saved and validated prompts.csv. Reload the page to use the updated set.")
    st.dataframe(pd.DataFrame([{k:r.get(k) for k in ["prompt_id","prompt_text","intent","journey_stage","topic","status","error"]} for r in filtered]),width="stretch",hide_index=True)
    flagged=[r for r in filtered if r.get("health_claim_flags")]
    if flagged:
        st.warning("Potential supplement health-claim language detected. This automated flag is for human review only.")
        st.dataframe(pd.DataFrame([{"Prompt":r.get("prompt_id"),"Flags":", ".join(r["health_claim_flags"]),"Excerpt":(r.get("answer") or "")[:300]} for r in flagged]),use_container_width=True,hide_index=True)
with tabs[2]:
    st.subheader("Brand visibility")
    by_intent=[]
    for intent in sorted({r.get("intent") for r in filtered}):
        subset=[r for r in filtered if r.get("intent")==intent]; mm=metrics(subset,cfg["brand"],cfg["competitors"])
        by_intent.append({"Intent":intent,"Successful responses":mm["successful"],"Mention %":mm["brand_mention"]["percent"],"Citation %":mm["brand_citation"]["percent"],"Recommendation %":mm["brand_recommendation"]["percent"]})
    st.dataframe(pd.DataFrame(by_intent),width="stretch",hide_index=True)
    by_journey=[]
    for journey in sorted({r.get("journey_stage") for r in filtered if r.get("journey_stage")}):
        subset=[r for r in filtered if r.get("journey_stage")==journey]; mm=metrics(subset,cfg["brand"],cfg["competitors"])
        by_journey.append({"Buyer journey":journey,"Successful responses":mm["successful"],"Mention %":mm["brand_mention"]["percent"],"Citation %":mm["brand_citation"]["percent"],"Recommendation %":mm["brand_recommendation"]["percent"]})
    st.write("By buyer journey"); st.dataframe(pd.DataFrame(by_journey),width="stretch",hide_index=True)
    st.caption("Rates use successful responses in each displayed group as denominator.")
with tabs[3]:
    st.subheader("Competitor analysis")
    st.dataframe(pd.DataFrame([{"Competitor":n,"Mention":f"{v['mention']['count']}/{v['mention']['denominator']} ({v['mention']['percent']}%)","Citation":f"{v['citation']['count']}/{v['citation']['denominator']} ({v['citation']['percent']}%)","Recommendation":f"{v['recommendation']['count']}/{v['recommendation']['denominator']} ({v['recommendation']['percent']}%)"} for n,v in m["competitors"].items()]),width="stretch",hide_index=True)
with tabs[4]:
    st.subheader("Citation source explorer")
    source_rows=[]
    for r in filtered:
        for c in r.get("citations",[]):
            domain=c.get("url","").split("/")[2] if "://" in c.get("url","") else ""
            from source_classifier import classify_domain
            source_rows.append({"Prompt":r.get("prompt_id"),"Title":c.get("title"),"URL":c.get("url"),"Domain":domain,"Source type":classify_domain(domain,cfg.get("source_mappings",{}))})
    source_types=sorted({x["Source type"] for x in source_rows})
    selected_source_types=st.multiselect("Source type",source_types,default=source_types)
    source_rows=[x for x in source_rows if x["Source type"] in selected_source_types]
    st.dataframe(pd.DataFrame(source_rows),width="stretch",hide_index=True)
    st.caption("Domain classification is available in the methodology and uses editable explicit mappings plus conservative rules.")
with tabs[5]:
    st.subheader("Citation Opportunity Intelligence")
    ops=generate_opportunities(filtered,cfg.get("source_mappings",{}))
    if not ops: st.write("No rule-triggered opportunities in this filtered set.")
    for o in ops:
        with st.expander(f"{o['priority']} · {o['title']} · confidence {o['confidence']}"):
            st.write("**Observed finding:** "+o["observed_finding"]); st.write("**Interpretation:** "+o["business_relevance"])
            st.write("**Recommended action:** "+o["recommended_action"]); st.write("**Prompts:** "+", ".join(o["prompt_ids"]))
            st.caption(o["priority_reason"]+" "+o["confidence_reason"])
            for evidence in o["evidence"]:
                st.markdown(f"**{evidence['prompt_id']} excerpt:** {evidence['excerpt']}")
                for url in evidence["source_urls"]: st.markdown(f"- [{url}]({url})")
with tabs[6]:
    st.subheader("Recommended marketing actions")
    st.write("Actions are evidence-linked hypotheses for human review, not claims about why an AI system cited a page.")
    st.dataframe(pd.DataFrame([{k:o[k] for k in ["title","observed_finding","prompt_ids","recommended_action","priority","confidence","priority_reason","confidence_reason"]} for o in generate_opportunities(filtered,cfg.get("source_mappings",{}))]),width="stretch",hide_index=True)
with tabs[7]:
    st.subheader("Export and reporting")
    out=ROOT/"reports"/("demo" if st.session_state.demo else "live")
    htmlp=out/"report.html"
    if st.button("Generate report files"):
        out=ROOT/"reports"/("demo" if st.session_state.demo else "live"); out.mkdir(parents=True,exist_ok=True)
        csvp=export_csv(filtered,out/"scan_results.csv"); htmlp=export_html(filtered,cfg,out/"report.html")
        st.success(f"Created {csvp} and {htmlp}")
    st.download_button("Download results CSV",data=pd.DataFrame(filtered).to_csv(index=False),file_name="geo_results.csv",mime="text/csv")
    if htmlp.exists():
        st.download_button("Download HTML report",data=htmlp.read_bytes(),file_name="geo_citation_report.html",mime="text/html")
    else:
        st.caption("Click Generate report files to prepare the HTML report download.")
