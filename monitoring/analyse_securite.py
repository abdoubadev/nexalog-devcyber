from pathlib import Path
import sys

logs = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "logs"
app = (logs / "nexatrack-security.log").read_text(errors="replace").splitlines()
waf = (logs / "nexatrack-waf.log").read_text(errors="replace").splitlines()

denied = sum(":ACCESS_DENIED " in line for line in app)
views = sum(":AWARENESS_PAGE_VIEW " in line for line in app)
reports = sum(":AWARENESS_REPORTED " in line for line in app)
blocked = sum("modsecurity: access denied" in line.lower() for line in waf)

print("=== NEXALOG SOC - ANALYSE DE SECURITE ===")
print(f"Acces refuses : {denied}")
print(f"Requetes bloquees par le WAF : {blocked}")
print(f"Consultations sensibilisation : {views}")
print(f"Signalements utilisateurs : {reports}")

if denied >= 1:
    print("[ALERTE] Tentative d acces non autorisee - investigation requise")
if blocked >= 1:
    print("[ALERTE] Requete suspecte bloquee par le WAF")
if denied == 0 and blocked == 0:
    print("[OK] Aucun blocage de securite detecte dans les journaux analyses")
print("=== FIN DE L ANALYSE ===")
