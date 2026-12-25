import json, os, tempfile, unittest, zipfile
from pathlib import Path
os.environ["AURORA_HOME"]=tempfile.mkdtemp()
from aurora import core
class T(unittest.TestCase):
 def apk(self,tmp):
  p=Path(tmp)/"sample.apk"
  with zipfile.ZipFile(p,"w") as z:
   z.writestr("AndroidManifest.xml","x"); z.writestr("classes.dex",b"hello aurora world test")
  return p
 def test_validate_archive(self):
  with tempfile.TemporaryDirectory() as t:
   p=self.apk(t); info=core.archive_info(p); self.assertTrue(info["manifest_present"]); self.assertEqual(info["dex_files"],["classes.dex"])
 def test_extract_safety(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/"bad.apk"
   with zipfile.ZipFile(p,"w") as z: z.writestr("../evil.txt","x")
   with self.assertRaises(ValueError): core.extract(p,Path(t)/"out")
 def test_dex_and_report(self):
  with tempfile.TemporaryDirectory() as t:
   p=self.apk(t); dest,n=core.dex_strings(p,Path(t)/"s.txt"); self.assertGreater(n,0)
   r=core.inspect(p); saved=core.save_report(r,Path(t)/"r.json"); self.assertTrue(json.loads(saved.read_text()))
 def test_profiles(self):
  items=core.add_profile("GlassKey","com.glasskey.app","output"); self.assertEqual(items[-1]["package"],"com.glasskey.app")
if __name__=="__main__": unittest.main()
