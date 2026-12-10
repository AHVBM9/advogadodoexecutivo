"""Otimização para buscadores e IAs (GEO): dados estruturados, FAQ estático e página de perguntas frequentes."""
import re, json, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://advogadodoexecutivo.com.br'
TODAY = '2026-12-10'
WA = 'https://wa.me/5561998960202'

ADVOGADO = {
    "@type": "Person", "@id": f"{SITE}/#afonso",
    "name": "Afonso Henrique Vidigal Botelho de Magalhães",
    "alternateName": "Afonso Magalhães",
    "jobTitle": "Advogado trabalhista",
    "description": "Advogado trabalhista com mais de 45 anos de atuação, inscrito na OAB/RJ sob o nº 178.787 e na OAB/DF sob o nº 42.071. Atua em casos de executivos, gestores e profissionais contratados como PJ.",
    "image": f"{SITE}/img/afonso-retrato.jpg",
    "url": f"{SITE}/",
    "telephone": "+55-61-99896-0202",
    "email": "afonsomagalhaesadvogados@gmail.com",
    "worksFor": {"@id": f"{SITE}/#escritorio"},
    "knowsAbout": ["Direito do Trabalho", "Rescisão de contrato de executivos", "Pejotização e vínculo de emprego",
                   "Bônus, PLR e stock options", "Cargo de confiança e horas extras", "Cláusula de não concorrência",
                   "Empregado hipersuficiente"],
    "hasCredential": [
        {"@type": "EducationalOccupationalCredential", "credentialCategory": "Inscrição na OAB/DF nº 42.071",
         "recognizedBy": {"@type": "Organization", "name": "Ordem dos Advogados do Brasil, Seccional do Distrito Federal"}},
        {"@type": "EducationalOccupationalCredential", "credentialCategory": "Inscrição na OAB/RJ nº 178.787",
         "recognizedBy": {"@type": "Organization", "name": "Ordem dos Advogados do Brasil, Seccional do Rio de Janeiro"}}],
    "sameAs": ["https://www.youtube.com/@advogadodoexecutivo", "https://www.instagram.com/advogadodoexecutivo"],
}

ESCRITORIO = {
    "@type": "LegalService", "@id": f"{SITE}/#escritorio",
    "name": "Advogado do Executivo | Afonso Magalhães & Advogados",
    "alternateName": ["Advogado do Executivo", "Afonso Magalhães & Advogados"],
    "description": "Advocacia trabalhista em Brasília e on-line em todo o Brasil, com foco em executivos, diretores, gerentes, supervisores e profissionais contratados como PJ: rescisão e acordo de saída, bônus, PLR e stock options, cargo de confiança, não concorrência e reconhecimento de vínculo de emprego.",
    "url": f"{SITE}/",
    "logo": f"{SITE}/img/logo.png",
    "image": f"{SITE}/img/afonso-mesa.jpg",
    "telephone": "+55-61-99896-0202",
    "email": "afonsomagalhaesadvogados@gmail.com",
    "address": {"@type": "PostalAddress", "streetAddress": "SHIS QL 6, Conjunto 11, Casa 16, Lago Sul",
                "addressLocality": "Brasília", "addressRegion": "DF", "addressCountry": "BR"},
    "areaServed": [{"@type": "City", "name": "Brasília"}, {"@type": "AdministrativeArea", "name": "Distrito Federal"},
                   {"@type": "Country", "name": "Brasil"}],
    "availableLanguage": "pt-BR",
    "founder": {"@id": f"{SITE}/#afonso"},
    "employee": {"@id": f"{SITE}/#afonso"},
    "knowsAbout": ADVOGADO["knowsAbout"],
    "sameAs": ADVOGADO["sameAs"],
    "contactPoint": {"@type": "ContactPoint", "contactType": "atendimento", "telephone": "+55-61-99896-0202",
                     "areaServed": "BR", "availableLanguage": "pt-BR"},
}

WEBSITE = {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "Advogado do Executivo",
           "inLanguage": "pt-BR", "publisher": {"@id": f"{SITE}/#escritorio"}}

# Perguntas da página inicial (mesmas de antes, agora em HTML estático)
FAQ_HOME = [
 ("Ganho acima de duas vezes o teto do INSS. Tenho os mesmos direitos?", "A CLT (art. 444, parágrafo único) permite ao empregado com diploma de nível superior e salário a partir de duas vezes o teto do INSS negociar mais livremente algumas condições. Essa liberdade tem limites: direitos constitucionais e diversas garantias legais continuam valendo, e cláusulas abusivas podem ser questionadas."),
 ("Existe prazo para entrar com uma ação trabalhista?", "Sim. Em regra, são dois anos a partir do fim do contrato, e podem ser cobrados valores dos últimos cinco anos contados da data da ação. Quanto antes o caso for analisado, mais caminhos ficam abertos."),
 ("Ainda estou na empresa. Posso buscar orientação?", "Pode, e muitas vezes é o melhor momento: dá para revisar um aditivo, preparar uma negociação de saída ou organizar documentos, sob sigilo profissional."),
 ("Sou contratado como PJ. Vale a pena discutir o vínculo?", "Depende de como o trabalho acontece na prática e do que você busca. O tema também está em discussão nos tribunais superiores, inclusive no STF, por isso a análise precisa ser individual e atualizada."),
 ("Recebi uma proposta de acordo de saída. Devo assinar?", "Antes, vale conferir se os valores incluem todas as verbas devidas, como bônus proporcional, férias e FGTS, e o que você estaria renunciando ao dar quitação."),
 ("O atendimento é apenas em Brasília?", "Não. O atendimento é on-line para todo o Brasil e presencial em Brasília."),
]

AREAS = [
 ("Desligamento", "Rescisão e pacote de saída", "Conferência das verbas rescisórias, negociação do pacote de saída e revisão do termo de acordo antes da assinatura."),
 ("Remuneração", "Bônus, PLR e stock options", "Metas alteradas no meio do ciclo, bônus não pago após a saída, regras de vesting e incentivos de longo prazo."),
 ("Jornada", "Cargo de confiança e horas extras", "Nem todo gestor está fora do controle de jornada: a lei exige poderes reais de gestão e gratificação mínima de 40%."),
 ("Vínculo", "Contratação como PJ", "Contratos de prestação de serviço que, na prática, funcionam como emprego, e os direitos que isso pode envolver."),
 ("Contrato", "Revisão antes de assinar", "Proposta, contrato e aditivos: não concorrência, confidencialidade, metas, transferência e expatriação."),
 ("Conduta", "Justa causa e assédio", "Defesa em dispensa por justa causa, pressão para pedir demissão e assédio moral em ambiente de gestão."),
]

# Página /perguntas-frequentes/: agrupada por tema
FAQ_PAGE = [
 ("Sobre o atendimento", [
  ("Quem é o Advogado do Executivo?", "É a marca de atendimento a executivos e contratados PJ do advogado trabalhista Afonso Henrique Vidigal Botelho de Magalhães (Afonso Magalhães), do escritório Afonso Magalhães & Advogados. Ele tem mais de 45 anos de advocacia trabalhista e é inscrito na OAB/DF sob o nº 42.071 e na OAB/RJ sob o nº 178.787."),
  ("Há um advogado trabalhista em Brasília para executivos e gestores?", "Sim. O atendimento presencial é feito no escritório no Lago Sul (SHIS QL 6, Conjunto 11, Casa 16, Brasília/DF), mediante agendamento. O foco são CEOs, diretores, superintendentes, gerentes, supervisores e profissionais contratados como PJ."),
  ("O atendimento é on-line para todo o Brasil?", "Sim. Conversas, análise de documentos e acompanhamento podem ser feitos por videochamada, WhatsApp e e-mail, e os processos trabalhistas tramitam eletronicamente, o que permite atuar em casos de qualquer estado."),
  ("Quem conduz o caso?", "O próprio advogado, do primeiro contato à conclusão. O cliente não é repassado a estagiários ou a terceiros."),
  ("Como agendar a primeira conversa?", "Pelo WhatsApp (61) 99896-0202, pelo e-mail afonsomagalhaesadvogados@gmail.com ou pelo formulário da página inicial. O contato inicial não gera obrigação, e tudo o que for relatado é protegido pelo sigilo profissional."),
  ("O que levar para a primeira conversa?", "O que tiver à mão: contrato de trabalho ou de prestação de serviços, aditivos, políticas de bônus, PLR ou stock options, holerites ou notas fiscais, e-mails relevantes e, se houver, a proposta de desligamento. Não é preciso ter tudo para a primeira conversa."),
 ]),
 ("Saída da empresa", [
  ("Fui demitido. Quais verbas devo receber?", "Na dispensa sem justa causa: saldo de salário, aviso prévio proporcional (30 dias mais 3 por ano trabalhado, até 90), férias vencidas e proporcionais com um terço, 13º proporcional, saque do FGTS com multa de 40% e, quando cabível, seguro-desemprego. O pagamento deve ocorrer em até 10 dias do fim do contrato."),
  ("O que é o acordo de saída do art. 484-A da CLT?", "É o encerramento do contrato de comum acordo. O aviso prévio indenizado e a multa do FGTS são pagos pela metade (multa de 20%), o empregado saca até 80% do FGTS e não recebe seguro-desemprego. Convém comparar a proposta com o que seria devido numa dispensa sem justa causa."),
  ("Posso levar a proposta de desligamento para analisar antes de assinar?", "Sim. Peça cópia de todos os documentos. Atenção especial à cláusula de quitação, a bônus e PLR proporcionais, a stock options e a cláusulas de não concorrência."),
  ("Estou sendo pressionado a pedir demissão. O que fazer?", "Não peça demissão sem antes avaliar o caso. Pressão, esvaziamento de funções ou assédio podem justificar outras saídas, como a rescisão indireta (CLT, art. 483), que garante as mesmas verbas da dispensa sem justa causa."),
  ("Qual o prazo para entrar com ação trabalhista?", "Dois anos a partir do fim do contrato, podendo ser cobrados valores dos últimos cinco anos contados da data do ajuizamento (Constituição, art. 7º, XXIX)."),
 ]),
 ("Remuneração e contrato", [
  ("Tenho direito à PLR proporcional se sair antes do pagamento?", "Em regra, sim: a Súmula 451 do TST garante a PLR proporcional aos meses trabalhados a quem sai antes da data do pagamento. O valor depende das regras e dos resultados do programa."),
  ("O que acontece com minhas stock options na demissão?", "Depende do regulamento do plano e do motivo da saída. Opções já adquiridas costumam poder ser exercidas por um prazo; as que ainda estão em carência variam conforme as regras de good leaver e bad leaver."),
  ("Gerente tem direito a horas extras?", "Só fica fora do controle de jornada quem tem poderes reais de gestão e recebe gratificação de função de pelo menos 40% do salário (CLT, art. 62, II). Sem esses requisitos, as horas extras podem ser devidas, ainda que o cargo tenha nome de gerente."),
  ("A cláusula de não concorrência é válida?", "Pode ser, desde que tenha prazo e território limitados, se restrinja à atividade concorrente e preveja compensação financeira pelo período de restrição. Sem esses elementos, a validade costuma ser questionada."),
  ("O que é o empregado hipersuficiente?", "É quem tem diploma de nível superior e salário igual ou maior que duas vezes o teto dos benefícios do INSS (CLT, art. 444, parágrafo único). Ele pode negociar diretamente mais condições com a empresa, mas continua com direitos como FGTS, férias e 13º."),
 ]),
 ("Contratados como PJ", [
  ("Sou PJ, mas trabalho como empregado. Tenho direitos trabalhistas?", "Pode ter. O que define o vínculo é como o trabalho acontece: subordinação a um superior, cumprimento de horário, pessoalidade, pagamento fixo mensal e continuidade. Quando esses elementos estão presentes, pode haver relação de emprego, com direito a férias, 13º, FGTS e demais verbas."),
  ("O STF proibiu discutir o vínculo de quem foi contratado como PJ?", "O tema da pejotização está em julgamento no STF (Tema 1.389), e isso afeta o andamento dos processos. Por isso, cada caso precisa de análise individual e atualizada antes de qualquer decisão, inclusive sobre a via negociada."),
 ]),
]


def ld(obj):
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def faq_ld(pairs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in pairs]}


def details(pairs):
    return ''.join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q, r in pairs)


# ---------- página inicial ----------
idx_path = ROOT / 'index.html'
idx = idx_path.read_text()
TITLE = 'Advogado trabalhista para executivos e contratados PJ | Brasília e on-line em todo o Brasil'
DESC = 'Advogado trabalhista em Brasília e on-line em todo o Brasil para CEOs, diretores, gerentes, supervisores e contratados PJ. Afonso Magalhães, mais de 45 anos de advocacia trabalhista, OAB/DF 42.071.'
idx = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', idx, flags=re.S)
idx = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', idx)
if 'rel="canonical"' not in idx:
    idx = idx.replace('<link rel="icon"', f'<link rel="canonical" href="{SITE}/">\n<link rel="icon"', 1)
idx = re.sub(r'\n?<script type="application/ld\+json">.*?</script>', '', idx, flags=re.S)
home_ld = {"@context": "https://schema.org", "@graph": [ESCRITORIO, ADVOGADO, WEBSITE, faq_ld(FAQ_HOME)]}
idx = idx.replace('</head>', ld(home_ld) + '\n</head>', 1)
# áreas e FAQ em HTML estático (robôs de IA geralmente não executam JavaScript)
areas_html = ''.join(f'<article><small>{a}</small><h3>{b}</h3><p>{c}</p></article>' for a, b, c in AREAS)
idx = re.sub(r'<div class="areas" id="areas">.*?</div>', f'<div class="areas" id="areas">{areas_html}</div>', idx, count=1, flags=re.S)
faq_block = ('<div class="wrap faq" id="faq"><span class="kicker">Dúvidas frequentes</span><h2>Antes de conversarmos</h2>'
             + details(FAQ_HOME)
             + '<p style="margin-top:26px"><a href="perguntas-frequentes/">Ver todas as perguntas frequentes</a></p></div>')
idx = re.sub(r'<div class="wrap faq" id="faq">.*?</div>\n</section>', faq_block + '\n</section>', idx, count=1, flags=re.S)
idx = re.sub(r'\nconst areas=\[.*?\.join\(\'\'\);\n', '\n', idx, count=1, flags=re.S)
idx = re.sub(r'\nconst faq=\[.*?\.join\(\'\'\)\);\n', '\n', idx, count=1, flags=re.S)
idx = idx.replace('<a href="#duvidas">Dúvidas</a>', '<a href="perguntas-frequentes/">Dúvidas</a>')
idx_path.write_text(idx)

# ---------- /perguntas-frequentes/ ----------
src = (ROOT / 'guias/index.html').read_text()
head = src[:src.index('<main>')]
foot = src[src.index('<footer>'):]
PT = 'Perguntas frequentes sobre advocacia trabalhista para executivos e PJ | Advogado do Executivo'
PD = 'Respostas sobre atendimento em Brasília e on-line, rescisão e acordo de saída, PLR, stock options, horas extras de gerentes, não concorrência e contratação como PJ.'
head = re.sub(r'<title>.*?</title>', f'<title>{PT}</title>', head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{PD}">', head)
head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{PT}">', head)
head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{PD}">', head)
head = head.replace(f'{SITE}/guias/', f'{SITE}/perguntas-frequentes/')
head = re.sub(r'<nav aria-label="Seções">.*?</nav>', '<nav aria-label="Seções"><a href="../">Início</a><a href="../pj/">Contratados PJ</a><a href="../artigos/">Artigos</a><a href="../guias/">Guias grátis</a></nav>', head, flags=re.S)
wa_msg = WA + '?text=' + urllib.parse.quote('Olá, Dr. Afonso. Li as perguntas frequentes do site e gostaria de conversar sobre o meu caso.')
head = re.sub(r'(<a class="btn" href=")https://wa\.me/[^"]*(")', r'\g<1>' + wa_msg + r'\2', head)
all_pairs = [p for _, ps in FAQ_PAGE for p in ps]
page_ld = {"@context": "https://schema.org", "@graph": [
    dict(faq_ld(all_pairs), **{"@id": f"{SITE}/perguntas-frequentes/#faq", "url": f"{SITE}/perguntas-frequentes/",
                               "inLanguage": "pt-BR", "dateModified": TODAY, "about": {"@id": f"{SITE}/#escritorio"},
                               "author": {"@id": f"{SITE}/#afonso"}}),
    ESCRITORIO, ADVOGADO]}
head = head.replace('</head>', ld(page_ld) + '\n<style>.faqgroup h2{font-size:34px;margin:52px 0 6px}.faqgroup:first-child h2{margin-top:0}.crumb{font-size:14px;color:#98a3b1;margin-bottom:22px}.crumb a{color:#c9d0da}</style>\n</head>', 1)
groups = ''.join(f'<div class="faqgroup"><h2>{g}</h2>{details(ps)}</div>' for g, ps in FAQ_PAGE)
main = f'''<main>
<section class="dark band"><div class="wrap">
<p class="crumb"><a href="../">Advogado do Executivo</a> / Perguntas frequentes</p>
<span class="kicker">Dúvidas frequentes</span>
<h1>Perguntas <em>frequentes</em></h1>
<p class="lead" style="margin-top:24px;max-width:760px">Advocacia trabalhista para executivos, gestores e contratados PJ, com atendimento presencial em Brasília e on-line em todo o Brasil. Afonso Magalhães, advogado trabalhista há mais de 45 anos (OAB/DF 42.071 · OAB/RJ 178.787).</p>
</div></section>
<section class="band paperband"><div class="wrap faq">
{groups}
<p class="note" style="margin-top:34px">Conteúdo informativo, atualizado em dezembro de 2026. Não substitui a análise individual do caso e não constitui promessa de resultado.</p>
<p><a href="../artigos/">Leia os artigos</a> · <a href="../guias/">Baixe os guias gratuitos</a> · <a href="../pj/">Contratados PJ</a></p>
</div></section>
<section class="dark band contact" id="contato"><div class="wrap">
<div><span class="kicker">Contato reservado</span><h2>Quer entender o seu caso?</h2><p class="lead">Atendimento on-line em todo o Brasil e presencial em Brasília.</p></div>
<div><div class="channels">
<div><small>WhatsApp</small><a href="{wa_msg}" target="_blank" rel="noopener">(61) 99896-0202</a></div>
<div><small>E-mail</small><a href="mailto:afonsomagalhaesadvogados@gmail.com">afonsomagalhaesadvogados@gmail.com</a></div>
<div><small>Endereço</small><a href="https://www.google.com/maps/search/?api=1&query=SHIS+QL+6+Conjunto+11+Casa+16+Lago+Sul+Bras%C3%ADlia" target="_blank" rel="noopener">SHIS QL 6, Conjunto 11, Casa 16 · Lago Sul, Brasília/DF</a></div>
</div><p class="note" style="margin-top:18px">Todo atendimento é protegido pelo sigilo profissional. O contato inicial não gera obrigação.</p></div>
</div></section>
</main>
'''
d = ROOT / 'perguntas-frequentes'; d.mkdir(exist_ok=True)
(d / 'index.html').write_text(head + main + foot)

# ---------- sitemap ----------
sm_path = ROOT / 'sitemap.xml'
sm = sm_path.read_text()
sm = sm.replace(f'<loc>{SITE}/</loc><lastmod>2026-11-27</lastmod>', f'<loc>{SITE}/</loc><lastmod>{TODAY}</lastmod>')
if '/perguntas-frequentes/' not in sm:
    sm = sm.replace('</urlset>', f'  <url><loc>{SITE}/perguntas-frequentes/</loc><lastmod>{TODAY}</lastmod></url>\n</urlset>')
sm_path.write_text(sm)

# ---------- llms.txt (resumo para robôs de IA) ----------
(ROOT / 'llms.txt').write_text(f'''# Advogado do Executivo

> Advocacia trabalhista em Brasília (DF) e on-line em todo o Brasil, conduzida pessoalmente por Afonso Henrique Vidigal Botelho de Magalhães (Afonso Magalhães), advogado trabalhista há mais de 45 anos, OAB/DF 42.071 e OAB/RJ 178.787, do escritório Afonso Magalhães & Advogados. Foco em CEOs, diretores, superintendentes, gerentes, supervisores e profissionais contratados como PJ.

- Atendimento presencial: SHIS QL 6, Conjunto 11, Casa 16, Lago Sul, Brasília/DF (com agendamento)
- Atendimento on-line: todo o Brasil
- WhatsApp: +55 61 99896-0202
- E-mail: afonsomagalhaesadvogados@gmail.com
- Áreas: rescisão e acordo de saída, bônus, PLR e stock options, cargo de confiança e horas extras, não concorrência, empregado hipersuficiente, justa causa e assédio, reconhecimento de vínculo de quem foi contratado como PJ

## Páginas

- [Página inicial]({SITE}/): apresentação, áreas de atuação e contato
- [Perguntas frequentes]({SITE}/perguntas-frequentes/): atendimento, saída da empresa, remuneração, contratados PJ
- [Contratados como PJ]({SITE}/pj/): quando a contratação por pessoa jurídica pode encobrir vínculo de emprego
- [Artigos]({SITE}/artigos/): acordo de saída, não concorrência, stock options, PLR proporcional, empregado hipersuficiente
- [Guias gratuitos]({SITE}/guias/): saída de executivo e contratação como PJ, em PDF
''')
print('ok')
