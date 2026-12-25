# Publicação educacional do PyFlix

Esta configuração usa Cloudflare Pages para o Angular, Render para a API e o BFF, e Neon para PostgreSQL. O navegador chama `/api/v1` no mesmo domínio do Pages; uma Pages Function encaminha essas requisições ao BFF. O BFF chama a API principal pela URL configurada no Render.

## 1. Criar o banco no Neon

1. Crie um projeto PostgreSQL no Neon e copie a connection string com SSL habilitado (`sslmode=require`).
2. No serviço `pyflix-api` do Render, configure `DATABASE_URL` com essa URL, trocando o prefixo `postgresql://` por `postgresql+psycopg://` para usar o driver Psycopg 3.
3. Não publique a connection string no repositório, no Angular ou em mensagens. Ela deve existir somente como variável privada do serviço da API.

O serviço da API executa `alembic upgrade head` antes de iniciar o servidor, aplicando as migrações existentes ao banco.

## 2. Criar a API e o BFF no Render

1. No Render, crie um Blueprint a partir do repositório. O arquivo `render.yaml` declara os dois serviços web gratuitos.
2. Configure `DATABASE_URL` para `pyflix-api` com a connection string do Neon.
3. Após a API ficar disponível, copie sua URL pública HTTPS e configure `PYFLIX_API_URL` no serviço `pyflix-bff` no formato `https://<host-da-api>/api/v1`.
4. Aguarde o BFF ficar saudável e copie sua origem pública HTTPS, sem caminho adicional.

Ambos os serviços usam `/health` como verificação de saúde. Nos planos gratuitos, serviços podem suspender após inatividade e demorar para responder ao primeiro acesso.

## 3. Publicar o Angular no Cloudflare Pages

Crie um projeto Pages conectado ao mesmo repositório e configure:

- **Root directory:** `frontend`
- **Build command:** `npm ci && npm run build`
- **Build output directory:** `dist/pyflix-frontend/browser`
- **Environment variable:** `BFF_API_URL` com a origem HTTPS do BFF, sem `/api/v1` no final

A pasta `frontend/functions/` contém o proxy de `/api/v1/*` para o BFF. Assim, o navegador e a aplicação ficam sob a mesma origem e não é necessário habilitar CORS no BFF.

## 4. Testar a publicação

1. Abra `/health` na URL da API e na URL do BFF; ambas devem responder com `{"status":"ok"}`.
2. Abra a URL do Pages e confira se o catálogo e os totais carregam.
3. Teste o cadastro e a remoção de um filme e recarregue a página para verificar a persistência no Neon.
4. Para inspecionar a integração, `/api/v1/home` no domínio do Pages deve retornar os totais e o catálogo compostos pelo BFF.

Os planos gratuitos são adequados para uma demonstração educacional, mas não oferecem disponibilidade contínua garantida. Mantenha cópias dos dados importantes e nunca envie segredos no frontend, em commits ou em capturas de tela.
