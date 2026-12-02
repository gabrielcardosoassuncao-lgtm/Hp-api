# Quiz Harry Potter

Quiz feito com **Django** que consome a **HP-API** (API de Harry Potter): aparece a foto de um
personagem e você escolhe o nome certo entre 4 opções.

## O que o projeto faz
- Quiz de 10 rodadas com foto do personagem e 4 opções de nome
- Corrige cada resposta, soma os pontos (guardados na sessão do Django) e mostra o resultado final
- Página `/sobre/` com as respostas para as perguntas do professor

## Respostas para o professor
1. **Qual é a página principal?** A rota `/` (view `home` em `quiz/views.py`, template `quiz/templates/quiz/home.html`). O jogo fica em `/jogar/`.
2. **Onde o código chama a API?** Em `quiz/views.py`, na função `buscar_personagens()` (linha com `requests.get`, marcada com `<<< CHAMADA DA API`). As perguntas são montadas em `_nova_pergunta()`.
3. **Qual API?** HP-API — https://hp-api.onrender.com/ (gratuita, sem chave). Endpoint: `/api/characters`.
4. **O que o projeto faz?** Quiz "quem é este personagem?" de Harry Potter com placar e resultado final.

## Como rodar
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Abra http://127.0.0.1:8000/

> Obs.: a HP-API gratuita pode demorar alguns segundos na primeira chamada (servidor "acordando").

## Tecnologias
Python, Django, requests, HTML/CSS (sem frameworks de front-end).
