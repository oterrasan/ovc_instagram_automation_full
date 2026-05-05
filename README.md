# OVC Instagram Bot — Serviço Externo

## Deploy no Render (gratuito)

1. Crie conta em render.com
2. New → Web Service → conecte este repositório GitHub
3. Runtime: Docker
4. Clique em Create Web Service
5. Aguarde o deploy (3-5 minutos)

## Uso

### 1. Fazer login (apenas uma vez)
Acesse no navegador:
```
https://SEU-SERVICO.onrender.com/login
```
- Clique em "Abrir Instagram"
- Faça o login manualmente
- Clique em "Salvar sessão"
- Pronto — sessão salva, não precisa logar de novo

### 2. Verificar status
```
GET https://SEU-SERVICO.onrender.com/status
```

### 3. Publicar post (chamado pelo Admin OVC)
```
POST https://SEU-SERVICO.onrender.com/publish
Content-Type: application/json

{
  "image_url": "https://...",
  "caption": "Texto da legenda\n\n#ovalorcapital"
}
```

## Integração com Admin OVC
Após deploy, cole a URL do serviço nas Configurações do Admin OVC.
O Admin chama /publish automaticamente quando aprova um post para Instagram.
