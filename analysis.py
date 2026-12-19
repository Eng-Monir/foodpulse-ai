"""Análise transparente com regras, sem alegar uso de IA generativa."""
from collections import Counter, defaultdict
import re, unicodedata

def normal(s):
    s=unicodedata.normalize('NFKD',str(s).lower())
    return ''.join(c for c in s if not unicodedata.combining(c))

TOPICS={
 'Entrega':['entrega','atraso','atrasou','demorou','entregador','motoboy','prazo'],
 'Embalagem':['embalagem','vazou','sacola','amassada','derramou','lacrada'],
 'Qualidade':['sabor','frio','fria','comida','ingredientes','qualidade','refeicao'],
 'Atendimento':['atendente','atendimento','suporte','grosseiro','gentil','respondeu'],
 'Preço':['preco','caro','cara','taxa','valor','desconto','promocao'],
 'Aplicativo':['aplicativo','app','pagamento','cupom','travou','erro']}
POS=['otimo','excelente','adorei','gostei','delicioso','bom','boa','perfeito','recomendo','gentil','rapido']
NEG=['pessimo','horrivel','ruim','frio','fria','atrasou','demorou','vazou','erro','caro','cara','cancelado','faltou','grosseiro']
RECOMMEND={
 'Entrega':'Investigar horários de pico e prazos de entrega.',
 'Embalagem':'Testar a vedação e a resistência das embalagens.',
 'Qualidade':'Revisar padrões de preparo e conservação dos alimentos.',
 'Atendimento':'Revisar o fluxo de atendimento e resposta.',
 'Preço':'Verificar a comunicação de preços e taxas.',
 'Aplicativo':'Investigar o fluxo digital citado pelos clientes.',
 'Outros':'Revisar manualmente as reclamações sem categoria.'}

def has(text,word):return bool(re.search(r'(?<!\w)'+re.escape(word)+r'(?!\w)',text))

def classify(r):
    t=normal(r['text']); rating=int(r['rating'])
    positive=sum(has(t,w) for w in POS); negative=sum(has(t,w) for w in NEG)
    sentiment='Negativo' if rating<=2 or rating==3 and negative>positive else 'Positivo' if rating>=4 or rating==3 and positive>negative else 'Neutro'
    hits={topic:sum(has(t,w) for w in words) for topic,words in TOPICS.items()}
    topic=max(hits,key=hits.get) if any(hits.values()) else 'Outros'
    return {**r,'sentiment':sentiment,'topic':topic,'urgent':sentiment=='Negativo' and (rating==1 or has(t,'vazou') or has(t,'cancelado'))}

def summarize(reviews):
    classified=[classify(r) for r in reviews]; n=len(classified)
    sentiments=Counter(r['sentiment'] for r in classified)
    topics=Counter(r['topic'] for r in classified)
    monthly=defaultdict(lambda:{'total':0,'positive':0,'negative':0})
    for r in classified:
        k=r['date'][:7]; monthly[k]['total']+=1
        if r['sentiment']=='Positivo':monthly[k]['positive']+=1
        if r['sentiment']=='Negativo':monthly[k]['negative']+=1
    negatives=Counter(r['topic'] for r in classified if r['sentiment']=='Negativo')
    actions=[]
    for topic,count in negatives.most_common(5):
        evidence=[{'id':r['id'],'text':r['text']} for r in classified if r['sentiment']=='Negativo' and r['topic']==topic][:2]
        actions.append({'topic':topic,'count':count,'recommendation':RECOMMEND[topic],'evidence':evidence})
    return {'reviews':classified,'total':n,'average':round(sum(r['rating'] for r in classified)/n,1) if n else 0,
            'positive':sentiments['Positivo'],'negative':sentiments['Negativo'],'neutral':sentiments['Neutro'],
            'urgent':sum(r['urgent'] for r in classified),
            'topics':[{'name':x,'count':y} for x,y in topics.most_common()],
            'trend':[{'month':k,**v} for k,v in sorted(monthly.items())],
            'actions':actions,'method':'Análise demonstrativa por regras — não é IA generativa.'}
