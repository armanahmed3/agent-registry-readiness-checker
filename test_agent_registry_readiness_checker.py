import copy, json, os, unittest
from agent_registry_readiness_checker import check_registry, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","registry-export.json")
CLEAN={"registry":{"name":"Clean registry","as_of":"2026-12-31","assets":[
 {"name":"support-agent","kind":"agent","registered":True,"in_use":True,"owner":"ops",
  "version":"2.0.0","permissions":["tickets:read","tickets:reply"],"permissions_separated":True,
  "protocol":"A2A","last_reviewed":"2026-12-15","kill_switch":True},
 {"name":"lookup-tool","kind":"tool","registered":True,"in_use":True,"owner":"platform",
  "version":"1.1.0","permissions":["records:read"],"permissions_separated":True,
  "protocol":"MCP","last_reviewed":"2026-11-20","kill_switch":True}]}}
class RegistryCheckerTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_ungoverned(self):
        r=check_registry(self.fixture()); self.assertEqual(r["verdict"],"UNGOVERNED"); self.assertEqual(r["score"],0)
    def test_clean_registry_governed(self):
        r=check_registry(CLEAN); self.assertEqual(r["verdict"],"GOVERNED"); self.assertEqual(r["score"],100)
    def test_unregistered_in_use_flagged(self):
        self.assertEqual(check_registry(self.fixture())["unregistered_in_use"],["support-reply-agent"])
    def test_unregistered_not_in_use_ok(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["registered"]=False
        p["registry"]["assets"][0]["in_use"]=False
        self.assertEqual(check_registry(p)["score"],100)
    def test_no_owner_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["owner"]=""
        r=check_registry(p); self.assertEqual(r["score"],85); self.assertEqual(r["no_owner"],["support-agent"])
    def test_no_version_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][1]["version"]=""
        self.assertEqual(check_registry(p)["no_version"],["lookup-tool"])
    def test_broad_permissions_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["permissions"]=["*"]
        r=check_registry(p); self.assertEqual(r["broad_permissions"],["support-agent"]); self.assertEqual(r["score"],80)
    def test_permissions_not_separated_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["permissions_separated"]=False
        self.assertIn("support-agent",check_registry(p)["broad_permissions"])
    def test_no_protocol_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][1]["protocol"]=""
        self.assertEqual(check_registry(p)["no_protocol"],["lookup-tool"])
    def test_model_needs_no_protocol_or_kill_switch(self):
        p=copy.deepcopy(CLEAN)
        p["registry"]["assets"].append({"name":"triage-model","kind":"model","registered":True,
         "in_use":True,"owner":"ml","version":"3.2","permissions":["infer"],"permissions_separated":True,
         "protocol":"","last_reviewed":"2026-12-01","kill_switch":False})
        self.assertEqual(check_registry(p)["score"],100)
    def test_stale_review_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["last_reviewed"]="2026-01-01"
        self.assertEqual(check_registry(p)["stale_review"],["support-agent"])
    def test_missing_review_date_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["last_reviewed"]=""
        self.assertEqual(check_registry(p)["stale_review"],["support-agent"])
    def test_no_kill_switch_flagged(self):
        p=copy.deepcopy(CLEAN); p["registry"]["assets"][0]["kill_switch"]=False
        r=check_registry(p); self.assertEqual(r["no_kill_switch"],["support-agent"]); self.assertEqual(r["score"],80)
    def test_empty_registry_ungoverned_no_crash(self):
        r=check_registry({}); self.assertEqual(r["verdict"],"UNGOVERNED"); self.assertEqual(r["score"],0)
        self.assertIn(check_registry(None)["verdict"],("GOVERNED","REVIEW","UNGOVERNED"))
    def test_main_exit_code_ungoverned(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
