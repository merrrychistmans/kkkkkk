# Painel deepdarkCTI

Painel estático que acompanha as fontes de CTI do repositório [fastfire/deepdarkCTI](https://github.com/fastfire/deepdarkCTI):
fontes por categoria e status, commits recentes e **mudanças detectadas** (novas fontes, removidas, troca de status).

## Como publicar
1. Crie um repositório no GitHub e envie estes arquivos.
2. Em **Settings → Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/docs`.
3. Em **Settings → Actions → General → Workflow permissions**, marque *Read and write permissions*.
4. Em **Actions → Atualizar dados**, clique em *Run workflow* uma vez. Depois ele roda sozinho a cada 3 horas.

O painel fica em `https://<seu-usuario>.github.io/<repositorio>/`.

## Rodar localmente
```
git clone https://github.com/fastfire/deepdarkCTI.git
python3 parse.py deepdarkCTI docs/data.json
cd docs && python3 -m http.server 8000
```

## Segurança
O painel só lê os arquivos markdown do repositório. Ele não acessa nenhum site da lista. Endereços são mostrados desarmados
(`hxxp`, `[.]`) e sem link clicável. Se for testar se fontes estão vivas, faça isso só em ambiente isolado.
