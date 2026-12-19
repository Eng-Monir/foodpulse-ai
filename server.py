"""FoodPulse AI — servidor local com biblioteca-padrão Python 3.10+."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import date,timedelta
from urllib.parse import urlparse
from pathlib import Path
import sqlite3,csv,io,json,os,mimetypes
from analysis import summarize
import local_ai
from ml_sentiment import MODEL, evaluate
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('FOODPULSE_DB',str(ROOT/'data/reviews.db')))
CHANNELS=['Aplicativo','Google','Instagram','WhatsApp','Pesquisa','Outro']
SAMPLES=[
('O pedido chegou 40 minutos atrasado e a comida estava fria.',2,'Aplicativo'),
('Ótimo atendimento, equipe muito gentil!',5,'Google'),
('A embalagem vazou e sujou toda a sacola.',1,'Aplicativo'),
('Preço justo, refeição deliciosa e bem servida.',5,'Instagram'),
('A entrega demorou e não recebi atualização do pedido.',2,'WhatsApp'),
('Adorei o sabor e a qualidade dos ingredientes.',5,'Google'),
('Taxa de entrega muito cara para uma distância curta.',2,'Aplicativo'),
('O atendente resolveu meu problema rapidamente.',5,'WhatsApp'),
('A comida veio morna e a embalagem amassada.',3,'Google'),
('Comida excelente e entrega rápida, recomendo!',5,'Aplicativo'),
('O app travou na hora do pagamento.',2,'Aplicativo'),
('A promoção anunciada não apareceu no pedido.',2,'Instagram'),
('Embalagem bem lacrada e refeição quentinha.',5,'Pesquisa'),
('Atendimento grosseiro quando pedi informação.',1,'WhatsApp'),
('Gostei do prato, porém o preço poderia ser melhor.',3,'Google'),
('Pedido cancelado sem explicação, muito ruim.',1,'Aplicativo'),
('Delicioso, tudo chegou dentro do prazo.',5,'Instagram'),
('O motoboy foi cordial e chegou no horário.',5,'Aplicativo'),
('Faltou um item e o suporte não respondeu.',1,'WhatsApp'),
('Qualidade consistente, ingredientes frescos.',4,'Google'),
('Vazou molho da embalagem durante o transporte.',2,'Aplicativo'),
('Boa variedade, mas o aplicativo apresentou erro.',3,'Pesquisa'),
('A atendente foi atenciosa e simpática.',5,'WhatsApp'),
('A refeição estava fria e o sabor ruim.',1,'Google'),
('A entrega atrasou mais de meia hora.',2,'Aplicativo'),
('Gostei da experiência, atendimento educado.',4,'Pesquisa'),
('Cupom de desconto não funcionou no app.',2,'Aplicativo'),
('Embalagem prática e bem fechada.',4,'Instagram'),
('Muito caro para a quantidade entregue.',2,'Google'),
('Tudo perfeito, pretendo pedir novamente.',5,'Aplicativo')]
class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            return super().__exit__(exc_type, exc_val, exc_tb)
        finally:
            self.close()

def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10,factory=ClosingConnection)
    c.row_factory=sqlite3.Row
    return c

def seed(c):
    today=date.today()
    for i,(t,r,ch) in enumerate(SAMPLES):
        d=(today-timedelta(days=(i*4+3)%94)).isoformat()
        c.execute('INSERT INTO reviews(text,rating,channel,date) VALUES (?,?,?,?)',(t,r,ch,d))

def init():
    with connect() as c:
        c.execute('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT NOT NULL, rating INTEGER NOT NULL, channel TEXT NOT NULL, date TEXT NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY)')
        if not c.execute("SELECT 1 FROM metadata WHERE key='initialized'").fetchone():
            if c.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]==0:seed(c)
            c.execute("INSERT INTO metadata VALUES ('initialized')")

def reviews():
    with connect() as c:return [dict(r) for r in c.execute('SELECT * FROM reviews ORDER BY date DESC,id DESC')]

def validate(d):
    if not isinstance(d,dict):raise ValueError('Dados inválidos.')
    if not isinstance(d.get('text'),str):raise ValueError('Texto inválido.')
    if isinstance(d.get('rating'),bool) or isinstance(d.get('rating'),float):raise ValueError('Nota deve ser inteira.')
    t=str(d.get('text','')).strip()
    if len(t)<3 or len(t)>1200:raise ValueError('Avaliação deve ter de 3 a 1200 caracteres.')
    try:r=int(d.get('rating',0))
    except (TypeError,ValueError):raise ValueError('Nota inválida.')
    if r not in (1,2,3,4,5):raise ValueError('Nota deve ser de 1 a 5.')
    ch=str(d.get('channel','Outro'))
    if ch not in CHANNELS:raise ValueError('Canal inválido.')
    dte=str(d.get('date',date.today().isoformat()))
    try:date.fromisoformat(dte)
    except ValueError:raise ValueError('Data inválida (AAAA-MM-DD).')
    return (t,r,ch,dte)

def from_csv(s):
    if len(s.encode())>1024*1024:raise ValueError('CSV deve ter no máximo 1 MB.')
    try:dialect=csv.Sniffer().sniff(s[:2048],delimiters=',;\t')
    except csv.Error:dialect=csv.excel
    rd=csv.DictReader(io.StringIO(s.lstrip('\ufeff')),dialect=dialect)
    if not rd.fieldnames:raise ValueError('CSV sem cabeçalho.')
    entries=[]
    for n,line in enumerate(rd,2):
        if n>501:raise ValueError('Máximo de 500 avaliações por importação.')
        line={str(k).strip().lower():v for k,v in line.items() if k}
        d={'text':line.get('texto',line.get('text','')),
           'rating':line.get('nota',line.get('rating','')),
           'channel':line.get('canal',line.get('channel','Outro')),
           'date':line.get('data',line.get('date',date.today().isoformat()))}
        try:entries.append(validate(d))
        except ValueError as e:raise ValueError(f'Linha {n}: {e}') from e
    if not entries:raise ValueError('Arquivo sem avaliações.')
    with connect() as c:c.executemany('INSERT INTO reviews(text,rating,channel,date) VALUES (?,?,?,?)',entries)
    return len(entries)

def export_csv():
    stream=io.StringIO();wr=csv.writer(stream);wr.writerow(['id','texto','nota','canal','data'])
    def secure(t):
        s=str(t)
        return "'"+s if s.lstrip()[:1] in ('=','+','-','@','\t','\r') else s
    for r in reviews():wr.writerow([r['id'],secure(r['text']),r['rating'],r['channel'],r['date']])
    return stream.getvalue().encode('utf-8-sig')

def ask_ai():
    return local_ai.analyze(reviews())


class Handler(BaseHTTPRequestHandler):
    def result(self,x,status=200):
        b=json.dumps(x,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/dashboard':
            data=summarize(reviews());data['ai_available']=bool(local_ai.model_name())
            return self.result(data)
        if path=='/api/health':return self.result({'ok':True,'version':'3.0'})
        if path=='/api/ml/evaluate':return self.result(evaluate())
        if path=='/api/export.csv':
            b=export_csv();self.send_response(200)
            self.send_header('Content-Type','text/csv; charset=utf-8')
            self.send_header('Content-Disposition','attachment; filename="foodpulse-avaliacoes.csv"')
            self.send_header('Content-Length',str(len(b)))
            self.end_headers();self.wfile.write(b);return
        if path=='/':path='/index.html'
        folder=(ROOT/'static').resolve();file=(folder/path.lstrip('/')).resolve()
        if not file.is_relative_to(folder) or not file.is_file():return self.result({'error':'Não encontrado.'},404)
        b=file.read_bytes();self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(str(file))[0] or 'application/octet-stream')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers();self.wfile.write(b)
    def body(self):
        size=int(self.headers.get('Content-Length','0'))
        if not 0<size<=1100000:raise ValueError('Requisição vazia ou muito grande.')
        try:return json.loads(self.rfile.read(size))
        except json.JSONDecodeError:raise ValueError('JSON inválido.')
    def do_POST(self):
        path=urlparse(self.path).path
        try:
            body=self.body()
            if not isinstance(body,dict):raise ValueError('Dados inválidos.')
            if path=='/api/reviews':
                values=validate(body)
                with connect() as c:c.execute('INSERT INTO reviews(text,rating,channel,date) VALUES (?,?,?,?)',values)
                return self.result({'ok':True},201)
            if path=='/api/import':return self.result({'imported':from_csv(str(body.get('csv','')))})
            if path=='/api/demo/reset':
                with connect() as c:c.execute('DELETE FROM reviews');seed(c)
                return self.result({'ok':True})
            if path=='/api/ai/analyze':return self.result(ask_ai())
            if path=='/api/ml/predict':
                if not isinstance(body,dict) or not isinstance(body.get('text'),str) or not 3<=len(body['text'].strip())<=1200:raise ValueError('Texto inválido.')
                return self.result({'sentiment':MODEL.predict(body['text']),'model':'multinomial-naive-bayes','training_data':'synthetic'})
            return self.result({'error':'Rota inexistente.'},404)
        except ValueError as e:return self.result({'error':str(e)},400)
    def do_PATCH(self):
        path=urlparse(self.path).path
        if not path.startswith('/api/reviews/'):return self.result({'error':'Rota inexistente.'},404)
        try:
            rid=int(path.rsplit('/',1)[-1]);data=validate(self.body())
            with connect() as c:cur=c.execute('UPDATE reviews SET text=?,rating=?,channel=?,date=? WHERE id=?',(*data,rid))
            return self.result({'ok':bool(cur.rowcount)},200 if cur.rowcount else 404)
        except ValueError as e:return self.result({'error':str(e)},400)
    def do_DELETE(self):
        path=urlparse(self.path).path
        try:
            if not path.startswith('/api/reviews/'):return self.result({'error':'Rota inexistente.'},404)
            rid=int(path.rsplit('/',1)[-1])
            with connect() as c:cur=c.execute('DELETE FROM reviews WHERE id=?',(rid,))
            return self.result({'ok':bool(cur.rowcount)},200 if cur.rowcount else 404)
        except ValueError:return self.result({'error':'ID inválido.'},400)

if __name__=='__main__':
    init();host=os.environ.get('HOST','127.0.0.1');port=int(os.environ.get('PORT','5000'))
    print(f'FoodPulse AI: http://{host}:{port}');ThreadingHTTPServer((host,port),Handler).serve_forever()
