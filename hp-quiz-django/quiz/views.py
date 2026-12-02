"""
PROJETO 3: Quiz Harry Potter
Quiz em Django: aparece a foto de um personagem e você escolhe o nome certo.

=============================================================================
 RESPOSTAS PARA O PROFESSOR (também aparecem em /sobre/ e no README.md)
=============================================================================
"""
import random
import time

import requests
from django.shortcuts import redirect, render

# ---- PERGUNTA 3: QUAL API? -> HP-API, API de Harry Potter (gratuita, sem chave)
API_URL = "https://hp-api.onrender.com/api/characters"
TOTAL_RODADAS = 10

RESPOSTAS = {
    "1) Qual é a página principal do projeto?":
        "A rota '/' (view `home` neste arquivo, template quiz/home.html): a tela "
        "inicial do quiz com o botão 'Começar'. O jogo em si fica em '/jogar/'.",
    "2) Onde o código chama a API?":
        "Neste arquivo (quiz/views.py), na função `buscar_personagens()`, na linha "
        "com `requests.get(...)` marcada com '<<< CHAMADA DA API'. As perguntas do "
        "quiz são montadas por `_nova_pergunta()` usando os dados dessa função.",
    "3) Qual API você está usando?":
        "HP-API (https://hp-api.onrender.com/), gratuita e sem chave. "
        "Endpoint usado: /api/characters.",
    "4) O que o projeto faz?":
        "É um quiz de 10 rodadas: mostra a foto de um personagem de Harry Potter e 4 "
        "opções de nome. O jogo corrige a resposta, soma os pontos (guardados na "
        "sessão do Django) e mostra o resultado final.",
}

# cache simples em memória (a API gratuita pode demorar na primeira chamada)
_cache = {"dados": None, "quando": 0.0}


def buscar_personagens():
    """Baixa os personagens da HP-API (só os que têm foto) e guarda em cache por 10 min."""
    agora = time.time()
    if _cache["dados"] and agora - _cache["quando"] < 600:
        return _cache["dados"]

    resp = requests.get(API_URL, timeout=30)  # <<< CHAMADA DA API
    resp.raise_for_status()
    dados = [p for p in resp.json() if p.get("image") and p.get("name")]
    _cache["dados"], _cache["quando"] = dados, agora
    return dados


def _nova_pergunta():
    """Sorteia um personagem certo + 3 nomes errados e embaralha as opções."""
    personagens = buscar_personagens()
    correto = random.choice(personagens)
    nomes_errados = list({p["name"] for p in personagens} - {correto["name"]})
    opcoes = random.sample(nomes_errados, 3) + [correto["name"]]
    random.shuffle(opcoes)
    return {"imagem": correto["image"], "correta": correto["name"], "opcoes": opcoes}


def home(request):
    """PÁGINA PRINCIPAL do projeto (rota '/')."""
    return render(request, "quiz/home.html", {"total": TOTAL_RODADAS})


def iniciar(request):
    """Zera o placar e começa um novo jogo."""
    request.session["pontos"] = 0
    request.session["rodada"] = 0
    request.session.pop("pergunta", None)
    request.session.pop("feedback", None)
    return redirect("jogar")


def jogar(request):
    """Mostra a pergunta atual (GET) e corrige a resposta (POST)."""
    if "rodada" not in request.session:
        return redirect("iniciar")

    if request.method == "POST":
        pergunta = request.session.get("pergunta")
        escolha = request.POST.get("opcao")
        if pergunta and escolha:
            acertou = escolha == pergunta["correta"]
            if acertou:
                request.session["pontos"] += 1
            request.session["rodada"] += 1
            request.session["feedback"] = {"acertou": acertou, "correta": pergunta["correta"]}
            request.session.pop("pergunta", None)
        return redirect("jogar")

    if request.session["rodada"] >= TOTAL_RODADAS:
        return redirect("resultado")

    pergunta = request.session.get("pergunta")
    if pergunta is None:  # só sorteia se não houver pergunta pendente (F5 não troca a pergunta)
        try:
            pergunta = _nova_pergunta()
        except requests.RequestException:
            return render(request, "quiz/jogar.html",
                          {"erro": "Não foi possível falar com a HP-API agora. "
                                   "Ela pode demorar na primeira chamada; tente de novo."})
        request.session["pergunta"] = pergunta

    return render(request, "quiz/jogar.html", {
        "pergunta": pergunta,
        "rodada": request.session["rodada"] + 1,
        "total": TOTAL_RODADAS,
        "pontos": request.session["pontos"],
        "feedback": request.session.pop("feedback", None),
    })


def resultado(request):
    """Tela final com a pontuação."""
    if "rodada" not in request.session:
        return redirect("iniciar")
    pontos = request.session["pontos"]
    if pontos == TOTAL_RODADAS:
        mensagem = "Perfeito! Você é um verdadeiro bruxo(a)!"
    elif pontos >= TOTAL_RODADAS * 0.6:
        mensagem = "Muito bem! Você conhece bem o mundo bruxo."
    else:
        mensagem = "Hora de reler os livros e rever os filmes!"
    return render(request, "quiz/resultado.html", {
        "pontos": pontos,
        "total": TOTAL_RODADAS,
        "mensagem": mensagem,
        "feedback": request.session.pop("feedback", None),
    })


def sobre(request):
    """Mostra as respostas para as perguntas do professor."""
    return render(request, "quiz/sobre.html", {"respostas": RESPOSTAS})
