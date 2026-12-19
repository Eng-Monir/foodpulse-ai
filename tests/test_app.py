import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from analysis import classify,summarize

class AnalysisTests(unittest.TestCase):
 def test_sentiment_from_rating(self):
  self.assertEqual(classify({'id':1,'text':'Entrega perfeita','rating':1,'channel':'Outro','date':'2026-11-01'})['sentiment'],'Negativo')
  self.assertEqual(classify({'id':2,'text':'Entrega ruim','rating':5,'channel':'Outro','date':'2026-11-01'})['sentiment'],'Positivo')
 def test_topic(self):
  self.assertEqual(classify({'id':3,'text':'A embalagem vazou','rating':2,'channel':'Outro','date':'2026-11-01'})['topic'],'Embalagem')
 def test_empty(self):
  s=summarize([]);self.assertEqual((s['total'],s['average'],s['urgent']),(0,0,0))
 def test_metrics(self):
  rows=[{'id':1,'text':'Chegou atrasado','rating':1,'channel':'Aplicativo','date':'2026-11-01'},
        {'id':2,'text':'Adorei','rating':5,'channel':'Google','date':'2026-11-02'}]
  a=summarize(rows);self.assertEqual(a['average'],3.0);self.assertEqual(a['total'],2)
  self.assertEqual(a['negative'],1);self.assertEqual(a['positive'],1)
  self.assertEqual(a['trend'][0]['total'],2)
class PersistenceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=server.DB;server.DB=Path(self.tmp.name)/'test.sqlite';server.init()
 def tearDown(self):server.DB=self.old;self.tmp.cleanup()
 def test_seed_and_roundtrip(self):
  before=len(server.reviews());self.assertEqual(before,len(server.SAMPLES))
  with server.connect() as c:c.execute('INSERT INTO reviews(text,rating,channel,date) VALUES (?,?,?,?)',server.validate({'text':'Gostei muito','rating':4,'channel':'Google','date':'2026-11-03'}))
  self.assertEqual(len(server.reviews()),before+1)
 def test_csv_success(self):
  count=server.from_csv('texto;nota;canal;data\n"Entrega atrasou";1;Aplicativo;2026-11-01\n')
  self.assertEqual(count,1)
 def test_csv_invalid_rolls_back(self):
  before=len(server.reviews())
  with self.assertRaises(ValueError):server.from_csv('texto;nota;canal;data\n"Bom";5;Google;2026-11-01\n"Nota errada";8;Google;2026-11-01\n')
  self.assertEqual(len(server.reviews()),before)
 def test_csv_formula_protection(self):
  with server.connect() as c:c.execute('INSERT INTO reviews(text,rating,channel,date) VALUES (?,?,?,?)',('=DANGEROUS_FORMULA',1,'Outro','2026-11-01'))
  self.assertIn("'=DANGEROUS_FORMULA",server.export_csv().decode('utf-8-sig'))
 def test_validation(self):
  for rating in [0,6,'abc']:
   with self.assertRaises(ValueError):server.validate({'text':'Teste exemplo','rating':rating})

if __name__=='__main__':unittest.main()
