"""Synthetic Portuguese examples authored for portfolio demonstration, not customer records."""
EXTRA = {
"Positivo": [
"o almoço chegou quentinho","o lanche estava muito gostoso","entregaram antes do horário combinado",
"fui atendido com muita atenção","comida saborosa e bem temperada","o motorista foi muito cordial",
"tudo veio certinho e sem vazamento","nunca tive problema com a entrega","não houve atraso no pedido",
"não tive dificuldade para pagar","o serviço foi impecável","adorei a organização da sacola",
"porções generosas e preço acessível","as pizzas estavam deliciosas","chegou quente e no prazo",
"o restaurante caprichou no preparo","o atendimento foi maravilhoso","a sobremesa estava incrível",
"voltarei a comprar com certeza","pedido completo e bem embalado","a entrega foi pontual",
"o produto superou minhas expectativas","o desconto funcionou perfeitamente","pagamento rápido e simples",
"o suporte respondeu e solucionou tudo","a comida tem ótima apresentação","fiquei muito satisfeito com a compra",
"o entregador foi respeitoso","gostei da rapidez do aplicativo","o molho estava delicioso",
"não tenho reclamações","nada a reclamar tudo excelente","o prato chegou fresco e quente",
"valeu a pena pelo preço","pedido entregue sem atrasos","o atendimento não foi ruim"
],
"Negativo": [
"meu jantar veio gelado","o pedido chegou atrasado","a sopa chegou fria",
"não gostei do atendimento","não recomendo esse lugar","a comida não estava boa",
"o sanduíche estava frio","o pagamento deu erro","a entrega foi muito atrasada",
"o aplicativo não abriu","o restaurante cobrou duas vezes","a sacola chegou rasgada",
"o entregador foi mal educado","a refeição veio queimada","a carne estava dura",
"o pedido demorou demais","o suporte não resolveu meu problema","recebi o pedido errado",
"o lanche ficou murcho","a embalagem estava aberta","o valor é abusivo",
"o cupom é inválido","a comida estava sem sabor","a entrega nunca chegou",
"o atendimento foi péssimo","o pedido veio incompleto","fiquei decepcionado com a qualidade",
"demora excessiva no preparo","o aplicativo ficou travando","o prato estava salgado demais",
"o pedido não chegou no horário","a comida não chegou quente","não valeu o preço",
"o atendimento não foi gentil","o reembolso não aconteceu","ninguém respondeu minha reclamação"
],
"Neutro": [
"pedi uma pizza de quatro queijos","o pedido foi feito pelo aplicativo","escolhi pagamento em dinheiro",
"o restaurante fica no centro","comprei um almoço e uma bebida","a entrega foi na portaria",
"o cardápio inclui massas e saladas","o pedido consta no histórico","a embalagem tem uma etiqueta",
"solicitei retirada às doze","a nota fiscal veio por email","o pedido foi para duas pessoas",
"a loja funciona de segunda a sábado","o menu contém pratos vegetarianos","usei um cupom cadastrado",
"o pagamento consta como aprovado","a entrega foi registrada no sistema","a sacola veio com talheres",
"o valor total foi cinquenta reais","selecionei o endereço comercial","comprei duas bebidas",
"o restaurante oferece retirada","pedi sem cebola","o prato tem arroz e feijão",
"a compra foi realizada ontem","o pedido inclui sobremesa","a taxa aparece separada no recibo",
"a entrega ocorreu à tarde","o pacote tem a marca da loja","escolhi a opção tamanho médio",
"o gerente informou o horário de abertura","o comprovante foi emitido hoje","a compra foi paga via pix",
"selecionei entrega agendada","o cardápio mostra os ingredientes","retirei o pedido no balcão"
]}
# Freeze this evaluation set independently of the regression reported by the user.
HOLDOUT = [
("o jantar estava saboroso e quente","Positivo"),("entregador educado e muito pontual","Positivo"),
("recomendo os pratos bem temperados","Positivo"),("não houve demora e o pacote veio intacto","Positivo"),
("adorei a atenção da equipe","Positivo"),("o pedido chegou rapidinho sem problemas","Positivo"),
("a porção foi generosa e gostosa","Positivo"),("o suporte solucionou a cobrança","Positivo"),
("o aplicativo foi simples de usar","Positivo"),("a comida foi incrível voltarei","Positivo"),
("o almoço chegou totalmente gelado","Negativo"),("o motorista demorou quase duas horas","Negativo"),
("não gostei da carne","Negativo"),("a entrega foi atrasada e o molho derramou","Negativo"),
("não consegui finalizar o pagamento","Negativo"),("a porção estava queimada","Negativo"),
("fiquei decepcionado com o lanche","Negativo"),("o pedido chegou aberto e incompleto","Negativo"),
("o atendimento não foi bom","Negativo"),("a promoção não funcionou no aplicativo","Negativo"),
("o menu inclui cinco tipos de pizza","Neutro"),("pedi o almoço pelo site","Neutro"),
("paguei por pix e recebi comprovante","Neutro"),("o pacote tem etiqueta com a nota","Neutro"),
("retirei duas porções no balcão","Neutro"),("a entrega ocorreu pela manhã","Neutro"),
("escolhi a bebida sem açúcar","Neutro"),("o pedido consta no aplicativo","Neutro"),
("a compra foi registrada na sexta","Neutro"),("o preço está no recibo","Neutro"),
("o prato estava gostoso mas a entrega atrasou","Negativo"),
("a comida chegou fria porém o atendimento foi gentil","Negativo"),
("não foi ruim, gostei do almoço","Positivo"),
("a entrega foi boa mas a comida estava horrível","Negativo"),
("não tenho opinião sobre a qualidade","Neutro"),
("o entregador veio de bicicleta","Neutro"),
]
REGRESSION = [("A comida estava fria e o pedido chegou muito atrasado.","Negativo")]
