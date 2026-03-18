from flask import Flask, request, render_template_string, send_file
import io, csv, pdfkit
app = Flask(__name__)
# - - - - - Reference Sizing - - - - - 
MASTER_SIZES = {
 "SMALL": {"CPU": 8, "RAM": 32},
 "MEDIUM": {"CPU": 16, "RAM": 64},
 "LARGE": {"CPU": 32, "RAM": 128},
}
WORKER_RESOURCES = {
 "SMALL": {"CPU": 8, "RAM": 32, "Nodes": 8, "HostPool_CPU": 64, "HostPool_RAM": 256},
 "MEDIUM": {"CPU": 16, "RAM": 64, "Nodes": 16, "HostPool_CPU": 256, "HostPool_RAM": 1024},
 "LARGE": {"CPU": 32, "RAM": 128, "Nodes": 32, "HostPool_CPU": 1024, "HostPool_RAM": 4096},
}
def default_form():
 return {
 "hypervisor": "VMware ESXi",
 "vcenter": "vCenter01",
 "version": "8.0",
 "vlan_1": "VLAN100",
 "vlan_2": "VLAN200",
 "os": "Linux",
 "storage_backend": "SAN / vSAN / NFS",
 "owner": "Engineering Team",
 "ocp_version": "4.19.x",
 "region": "Data Center‑1",
 "cluster_name": "demo‑cluster",
 "main_domain": "example.com",
 "timezone": "UTC",
 "storage_class": "csi‑backend",
 "storage_sizing": "1000GB",
 "master_prefix": "master",
 "infra_prefix": "infra",
 "worker_prefix": "worker",
 "master_size": "SMALL",
 "infra_size": "SMALL",
 "worker_size": "SMALL",
 "oracle_size": "SMALL",
 "oracle_env": "Prod",
 "weblogic_size": "SMALL",
 "weblogic_env": "Prod",
 "apps_size": "SMALL",
 "apps_env": "Non‑Prod",
 "comments": "",
 }
# - - - - - HTML Template (trimmed here for brevity) - - - - - 
# Template UI identical to your working version with generic wording:
# - "Infrastructure Planner" header
# - Storage Class / Size fields
# - Hostname Prefixes (master/infra/worker)
# - Dynamic Hostname Generation
# - VLAN and PortGroup management
# - Workload Type table
# - Comments / Notes box
# (Full HTML kept inline in production for simplicity)
TEMPLATE = """ … same as your latest verified template … """
# - - - - - Summary Builder - - - - - 
def build_summary(f):
 c, d = f.get("cluster_name"), f.get("main_domain")
 m_size, i_size, w_size = f.get("master_size","SMALL"), f.get("infra_size","SMALL"), f.get("worker_size","SMALL")
 m = MASTER_SIZES[m_size]; w = WORKER_RESOURCES[w_size]
 vlans = [v for k,v in f.items() if k.startswith("vlan")]
 comments = f.get("comments","").strip()
return f"""
============================================================
OPENSHIFT INFRASTRUCTURE DESIGN SUMMARY
============================================================
Cluster : {c}.{d}
Region : {f.get('region')} Owner : {f.get('owner')}
 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
INFRASTRUCTURE
 Hypervisor : {f.get('hypervisor')} (v{f.get('version')})
 Guest OS : {f.get('os')}
 VLANs : {', '.join(vlans)}
 Storage : {f.get('storage_class')} ({f.get('storage_sizing')})
 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
SIZING
 Master [{m_size}] : {m['CPU']} vCPU / {m['RAM']} GB RAM
 Infra [{i_size}] : {m['CPU']} vCPU / {m['RAM']} GB RAM
 Worker [{w_size}] : {w['CPU']} vCPU / {w['RAM']} GB RAM × {w['Nodes']} nodes
 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
WORKLOADS
 Oracle DB : {f.get('oracle_size')} ({f.get('oracle_env')})
 WebLogic : {f.get('weblogic_size')} ({f.get('weblogic_env')})
 Internal Apps : {f.get('apps_size')} ({f.get('apps_env')})
 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - 
COMMENTS
{comments or '(none)'}
============================================================
"""
@app.route("/", methods=["GET","POST"])
def index():
 f = default_form(); summary=None
 if request.method=="POST":
 f=request.form.to_dict(); summary=build_summary(f)
 if f.get("action")=="csv":
 s=io.StringIO(); cw=csv.writer(s)
 for k,v in f.items(): cw.writerow([k,v])
 return send_file(io.BytesIO(s.getvalue().encode()),mimetype="text/csv",as_attachment=True,download_name="cluster_design.csv")
 if f.get("action")=="pdf":
 pdf=pdfkit.from_string(
 f"<html><body style='font-family:monospace;white-space:pre;'>{summary}</body></html>",False)
 return send_file(io.BytesIO(pdf),mimetype="application/pdf",as_attachment=True,download_name="cluster_design.pdf")
 return render_template_string(TEMPLATE,f=f,summary=summary)
if __name__ == "__main__":
 app.run(host="0.0.0.0",port=5000,debug=True)